from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.db.models import Q, Count, F, Sum
from django.db.models.functions import Coalesce
from django.http import HttpResponseForbidden, JsonResponse
from django.core.paginator import Paginator
from .models import Question, Answer, AnswerVote, Major, QuestionCategory, Department, QuestionFeedback
from .forms import QuestionForm, AnswerForm, QuestionSearchForm, QuestionFeedbackForm
from admin_panel.models import AdvisorProfile
from notifications.models import Notification
from tuvansinhvien.rate_limit import check_rate_limit


# ============================================================
# HELPER: Filter queryset theo quyền truy cập câu hỏi riêng tư
# ============================================================
def _is_advisor(user):
    """User có phải tư vấn viên không (any role)?"""
    if not user.is_authenticated:
        return False
    return hasattr(user, 'advisorprofile') and user.advisorprofile is not None


def _filter_visible_questions(queryset, user):
    """
    Lọc queryset Question theo quyền xem:
    - Tư vấn viên (advisor) → thấy tất cả
    - User đăng nhập → thấy public + câu hỏi của chính mình (kể cả riêng tư)
    - Anonymous → chỉ thấy public
    """
    if _is_advisor(user):
        return queryset
    if user.is_authenticated:
        return queryset.filter(Q(is_public=True) | Q(user=user))
    return queryset.filter(is_public=True)


# ============================================================
# VIEWS
# ============================================================
def home(request):
    """
    Trang chủ: hiển thị các câu hỏi ĐƯỢC QUAN TÂM NHẤT (sort theo views_count).
    Lý do: từ phase này trở đi sinh viên không tự đặt câu hỏi qua form nữa
    (đã chuyển sang chatbot) → trang chủ ưu tiên những câu hỏi mà cộng đồng
    đã xem nhiều = có khả năng giải đáp được thắc mắc của người mới vào.
    """
    qs = _filter_visible_questions(
        Question.objects.select_related('major', 'major__department', 'category', 'user'),
        request.user,
    )
    # Chỉ lấy câu đã được trả lời để landing page có giá trị tham khảo cao
    popular_qs = (
        qs.filter(status='answered')
          .order_by('-views_count', '-created_at')
    )

    paginator = Paginator(popular_qs, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    categories = QuestionCategory.objects.annotate(
        question_count=Count('question', filter=Q(question__is_public=True))
    ).order_by('-question_count')

    departments = Department.objects.all().prefetch_related('major_set')

    return render(request, 'questions/home.html', {
        'popular_questions': page_obj,
        'page_obj': page_obj,
        'page_query': '',
        'categories': categories,
        'departments': departments,
    })


@login_required
def ask_question(request):
    """
    Lưu ý: Phase B sẽ thay flow này bằng chatbot intent gathering.
    Tạm giữ form cho backward compatibility / cho admin tự tạo.
    """
    if request.method == 'POST':
        limited, _ = check_rate_limit(request, scope='ask_question', limit=5, window_seconds=60)
        if limited:
            messages.error(request, 'Bạn gửi câu hỏi quá nhanh. Vui lòng thử lại sau 1 phút.')
            return render(request, 'questions/ask_question.html', {'form': QuestionForm(request.POST)}, status=429)

        form = QuestionForm(request.POST)
        if form.is_valid():
            question = form.save(commit=False)
            question.user = request.user
            question.save()
            messages.success(request, 'Câu hỏi của bạn đã được gửi thành công!')
            return redirect('profile')  # ← redirect về profile, không còn my_questions riêng
    else:
        form = QuestionForm()
    return render(request, 'questions/ask_question.html', {'form': form})


@login_required
def my_questions(request):
    """
    Giữ view này để URL cũ không 404, redirect về profile.
    """
    return redirect('profile')


def question_detail(request, pk):
    question = get_object_or_404(Question, pk=pk)

    # Kiểm tra quyền xem nếu là câu hỏi riêng tư
    if not question.can_view(request.user):
        return HttpResponseForbidden(
            "Câu hỏi này được đánh dấu riêng tư. "
            "Chỉ người đặt câu hỏi và tư vấn viên có thể xem."
        )

    # ─── Tăng views_count (loại trừ tác giả & advisor xem để moderate) ───
    # Pattern giống news_detail: dùng F() để tránh race condition khi nhiều
    # user xem song song.
    is_author = request.user.is_authenticated and request.user.id == question.user_id
    is_advisor_user = _is_advisor(request.user)
    if not is_author and not is_advisor_user:
        Question.objects.filter(pk=question.pk).update(views_count=F('views_count') + 1)
        question.views_count += 1  # cập nhật local instance để template hiển thị đúng

    answers = (
        question.answers.all()
        .select_related('user', 'user__advisorprofile', 'user__advisorprofile__department')
        .annotate(vote_score=Coalesce(Sum('votes__value'), 0))
        .order_by('-vote_score', 'created_at')
    )

    user_votes = {}
    if request.user.is_authenticated:
        user_votes = dict(
            AnswerVote.objects.filter(
                answer__question=question,
                user=request.user,
            ).values_list('answer_id', 'value')
        )
        for ans in answers:
            ans.current_user_vote = user_votes.get(ans.id, 0)

    related_questions = _filter_visible_questions(
        Question.objects.filter(
            Q(category=question.category) | Q(major=question.major)
        ).exclude(id=question.id),
        request.user,
    ).distinct().order_by('-views_count', '-created_at')[:4]

    # Đánh giá câu trả lời (CSAT)
    feedback = getattr(question, 'feedback', None)
    can_rate = (
        request.user.is_authenticated and
        request.user.id == question.user_id and
        question.status == 'answered'
    )
    feedback_form = None
    if can_rate:
        feedback_form = QuestionFeedbackForm(instance=feedback)

    author_display = question.get_author_display(request.user)

    return render(request, 'questions/question_detail.html', {
        'question': question,
        'author_display': author_display,
        'answers': answers,
        'user_votes': user_votes,
        'related_questions': related_questions,
        'feedback': feedback,
        'can_rate': can_rate,
        'feedback_form': feedback_form,
    })


@login_required
@require_POST
def vote_answer(request, answer_id):
    """
    Bình chọn Upvote (+1) hoặc Downvote (-1) cho câu trả lời.
    Nếu user bấm lại đúng loại vote đang chọn thì hủy vote (toggle).
    Hỗ trợ cả POST form thường lẫn AJAX JSON request.
    """
    answer = get_object_or_404(Answer.objects.select_related('question'), pk=answer_id)
    question = answer.question

    if not question.can_view(request.user):
        return HttpResponseForbidden("Bạn không có quyền bình chọn câu hỏi riêng tư này.")

    raw_val = request.POST.get('value')
    try:
        value = int(raw_val)
    except (TypeError, ValueError):
        value = 0

    if value not in (AnswerVote.UPVOTE, AnswerVote.DOWNVOTE):
        if request.headers.get('x-requested-with') == 'XMLHttpRequest':
            return JsonResponse({'error': 'Giá trị bình chọn không hợp lệ.'}, status=400)
        messages.error(request, 'Giá trị bình chọn không hợp lệ.')
        return redirect('question_detail', pk=question.pk)

    existing = AnswerVote.objects.filter(answer=answer, user=request.user).first()
    if existing:
        if existing.value == value:
            existing.delete()
            current_vote = 0
        else:
            existing.value = value
            existing.save(update_fields=['value', 'updated_at'])
            current_vote = value
    else:
        AnswerVote.objects.create(answer=answer, user=request.user, value=value)
        current_vote = value

    agg = AnswerVote.objects.filter(answer=answer).aggregate(
        score=Coalesce(Sum('value'), 0)
    )
    score = agg['score']

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({
            'answer_id': answer.id,
            'score': score,
            'user_vote': current_vote,
        })

    return redirect('question_detail', pk=question.pk)


@login_required
@require_POST
def submit_question_feedback(request, pk):
    """Người đặt câu hỏi đánh giá mức độ hài lòng về câu trả lời."""
    question = get_object_or_404(Question, pk=pk)

    if question.user_id != request.user.id:
        return HttpResponseForbidden("Chỉ người đặt câu hỏi mới có quyền đánh giá câu trả lời.")

    if question.status != 'answered':
        messages.error(request, 'Chỉ có thể đánh giá câu hỏi đã có câu trả lời.')
        return redirect('question_detail', pk=pk)

    feedback_instance = getattr(question, 'feedback', None)
    form = QuestionFeedbackForm(request.POST, instance=feedback_instance)

    if form.is_valid():
        feedback = form.save(commit=False)
        feedback.question = question
        feedback.user = request.user
        feedback.save()

        # Gửi thông báo tới tư vấn viên đã trả lời câu hỏi
        first_answer = question.answers.first()
        if first_answer and first_answer.user:
            advisor_user = first_answer.user
            Notification.notify(
                recipient=advisor_user,
                actor=request.user,
                verb=f"Sinh viên đã đánh giá {feedback.rating}★ cho câu trả lời của bạn: {question.title[:45]}",
                target_url=f"/admin-panel/questions/{question.id}/",
            )

        messages.success(request, 'Cảm ơn bạn đã gửi đánh giá! Ý kiến của bạn giúp nâng cao chất lượng tư vấn.')
    else:
        messages.error(request, 'Vui lòng chọn số sao đánh giá hợp lệ.')

    return redirect('question_detail', pk=pk)


def search_questions(request):
    """
    Tìm kiếm & lọc câu hỏi đa tiêu chí (từ khóa, khoa/đơn vị, loại câu hỏi,
    ngành học, mức sao đánh giá tối thiểu và sắp xếp theo lượt xem / hữu ích).
    """
    form = QuestionSearchForm(request.GET)
    questions = (
        Question.objects.filter(status='answered')
        .select_related('major', 'major__department', 'category', 'user', 'feedback')
    )

    sort_by = 'newest'
    if form.is_valid():
        query = form.cleaned_data.get('query')
        department = form.cleaned_data.get('department')
        category = form.cleaned_data.get('category')
        major = form.cleaned_data.get('major')
        min_rating = form.cleaned_data.get('min_rating')
        sort_by = form.cleaned_data.get('sort_by') or 'newest'

        if query:
            questions = questions.filter(
                Q(title__icontains=query) | Q(content__icontains=query)
            )
        if department:
            questions = questions.filter(major__department=department)
        if category:
            questions = questions.filter(category=category)
        if major:
            questions = questions.filter(major=major)
        if min_rating:
            questions = questions.filter(feedback__rating__gte=int(min_rating))

    questions = _filter_visible_questions(questions, request.user)
    questions = questions.annotate(helpful_score=Coalesce(Sum('answers__votes__value'), 0))

    if sort_by == 'views':
        questions = questions.order_by('-views_count', '-created_at')
    elif sort_by == 'helpful':
        questions = questions.order_by('-helpful_score', '-views_count', '-created_at')
    else:
        questions = questions.order_by('-created_at')

    # Build query string without 'page' for pagination links
    query_params = request.GET.copy()
    query_params.pop('page', None)
    page_query = query_params.urlencode()

    paginator = Paginator(questions, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'questions/search_questions.html', {
        'form': form,
        'questions': page_obj,
        'page_obj': page_obj,
        'page_query': page_query,
        'sort_by': sort_by,
    })


def popular_questions(request):
    """
    Câu hỏi thường gặp: hiển thị câu hỏi đã trả lời, sort theo lượt xem giảm dần.
    """
    qs = _filter_visible_questions(
        Question.objects.filter(status='answered').select_related('major', 'major__department', 'category', 'user'),
        request.user,
    ).order_by('-views_count', '-created_at')

    return render(request, 'questions/popular_questions.html', {
        'questions': qs,
    })


def category_questions(request, category_id):
    category = get_object_or_404(QuestionCategory, id=category_id)
    qs = Question.objects.filter(category=category).select_related('major', 'major__department', 'category', 'user')
    qs = _filter_visible_questions(qs, request.user).order_by('-created_at')

    return render(request, 'questions/category_questions.html', {
        'category': category,
        'questions': qs,
    })


def major_questions(request, major_id):
    major = get_object_or_404(Major, id=major_id)
    qs = Question.objects.filter(major=major).select_related('major', 'major__department', 'category', 'user')
    qs = _filter_visible_questions(qs, request.user).order_by('-created_at')

    return render(request, 'questions/major_questions.html', {
        'major': major,
        'questions': qs,
    })


def advisor_list(request):
    """
    Sổ tay ban tư vấn — trang public hiển thị danh bạ tư vấn viên.
    CHỈ hiện role='advisor', KHÔNG hiện admin hệ thống (admin là kỹ thuật, không phải BTV).
    Bảng phẳng có cột STT, Họ tên, SĐT, Email, Ảnh, Đơn vị.
    """
    advisors_qs = (
        AdvisorProfile.objects
        .filter(role='advisor')
        .select_related('user', 'department')
        .order_by('department__name', 'user__last_name', 'user__first_name', 'user__username')
    )

    department_id = request.GET.get('department', '').strip()
    selected_dept = None
    if department_id:
        try:
            selected_dept = Department.objects.get(id=int(department_id))
            advisors_qs = advisors_qs.filter(department=selected_dept)
        except (ValueError, Department.DoesNotExist):
            selected_dept = None

    departments = Department.objects.order_by('name')

    return render(request, 'questions/advisor_list.html', {
        'advisors': list(advisors_qs),
        'departments': departments,
        'selected_dept': selected_dept,
        'total': advisors_qs.count(),
    })


def user_guide(request):
    """Trang Hướng dẫn sử dụng Hệ thống Tư vấn Sinh viên HCMUTE."""
    return render(request, 'questions/user_guide.html')


def contact_page(request):
    """Trang Liên hệ Ban Tư vấn & Văn phòng Khoa HCMUTE."""
    departments = Department.objects.all().order_by('name')
    return render(request, 'questions/contact.html', {
        'departments': departments,
    })
