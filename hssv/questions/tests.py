from django.test import TestCase
from django.urls import reverse
from accounts.models import CustomUser
from .models import Department, Major, QuestionCategory, Question, Answer, AnswerVote, QuestionFeedback


class QuestionsWeek4TestCase(TestCase):
    """
    Bộ kiểm thử tự động Tuần 4 cho phân hệ Questions:
    - TC-15: Cơ chế Upvote/Downvote câu trả lời, toggle hủy vote và xếp hạng theo điểm.
    - TC-16: Phân quyền chặn bình chọn trái phép trên câu hỏi riêng tư (HTTP 403).
    - TC-17: Bộ lọc tìm kiếm đa tiêu chí (Khoa, mức đánh giá, sắp xếp theo lượt xem / hữu ích).
    """

    def setUp(self):
        self.student1 = CustomUser.objects.create_user(
            username='sv_tuan4_1',
            password='Password123!',
            user_type='student',
            first_name='An',
            last_name='Nguyễn',
        )
        self.student2 = CustomUser.objects.create_user(
            username='sv_tuan4_2',
            password='Password123!',
            user_type='student',
            first_name='Bình',
            last_name='Trần',
        )
        self.advisor = CustomUser.objects.create_user(
            username='tvv_tuan4',
            password='Password123!',
            user_type='advisor',
            first_name='Giảng',
            last_name='Viên',
        )

        self.dept_cntt = Department.objects.create(name='Khoa Công nghệ Thông tin')
        self.dept_ck = Department.objects.create(name='Khoa Cơ khí Chế tạo máy')

        self.major_cntt = Major.objects.create(name='Kỹ thuật Phần mềm', department=self.dept_cntt)
        self.major_ck = Major.objects.create(name='Công nghệ Chế tạo máy', department=self.dept_ck)

        self.category = QuestionCategory.objects.create(name='Quy chế đào tạo')

        self.public_q = Question.objects.create(
            user=self.student1,
            title='Hỏi về điều kiện xét tốt nghiệp CNTT',
            content='Em cần tích lũy bao nhiêu tín chỉ và chuẩn ngoại ngữ nào?',
            major=self.major_cntt,
            category=self.category,
            status='answered',
            is_public=True,
            views_count=50,
        )
        self.ans1 = Answer.objects.create(
            question=self.public_q,
            user=self.advisor,
            content='Câu trả lời 1: Cần hoàn thành đủ 150 tín chỉ.',
        )
        self.ans2 = Answer.objects.create(
            question=self.public_q,
            user=self.advisor,
            content='Câu trả lời 2: Bổ sung chứng chỉ TOEIC >= 550.',
        )

    def test_tc15_answer_upvote_downvote_toggle_and_ranking(self):
        self.client.force_login(self.student2)
        vote_url_ans2 = reverse('vote_answer', args=[self.ans2.id])

        # 1. Upvote ans2 qua AJAX
        res_up = self.client.post(
            vote_url_ans2,
            {'value': '1'},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(res_up.status_code, 200)
        self.assertEqual(res_up.json()['score'], 1)
        self.assertEqual(res_up.json()['user_vote'], 1)

        # 2. Kiểm tra ans2 (score=1) được xếp TRÊN ans1 (score=0) ở question_detail
        detail_res = self.client.get(reverse('question_detail', args=[self.public_q.id]))
        self.assertEqual(detail_res.status_code, 200)
        ordered_ids = [a.id for a in detail_res.context['answers']]
        self.assertEqual(ordered_ids, [self.ans2.id, self.ans1.id])

        # 3. Bấm lại Upvote để toggle hủy vote -> score về 0
        res_toggle = self.client.post(
            vote_url_ans2,
            {'value': '1'},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(res_toggle.status_code, 200)
        self.assertEqual(res_toggle.json()['score'], 0)
        self.assertEqual(res_toggle.json()['user_vote'], 0)

        # 4. Chuyển sang Downvote (-1)
        res_down = self.client.post(
            vote_url_ans2,
            {'value': '-1'},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(res_down.status_code, 200)
        self.assertEqual(res_down.json()['score'], -1)
        self.assertEqual(res_down.json()['user_vote'], -1)

    def test_tc16_vote_private_question_permission_denied(self):
        private_q = Question.objects.create(
            user=self.student1,
            title='Câu hỏi riêng tư về cảnh báo học vụ',
            content='Nội dung nhạy cảm cá nhân.',
            major=self.major_cntt,
            category=self.category,
            status='answered',
            is_public=False,
        )
        private_ans = Answer.objects.create(
            question=private_q,
            user=self.advisor,
            content='Em liên hệ trực tiếp cố vấn học tập để xử lý.',
        )

        # student2 không phải chủ câu hỏi và không phải tư vấn viên -> bị chặn 403
        self.client.force_login(self.student2)
        res = self.client.post(reverse('vote_answer', args=[private_ans.id]), {'value': '1'})
        self.assertEqual(res.status_code, 403)
        self.assertFalse(AnswerVote.objects.filter(answer=private_ans).exists())

    def test_tc17_advanced_search_multi_criteria_and_sorting(self):
        # Tạo thêm câu hỏi ở Khoa Cơ khí với views cao hơn và feedback 5 sao
        q_ck = Question.objects.create(
            user=self.student1,
            title='Thực tập doanh nghiệp Khoa Cơ khí',
            content='Quy trình đăng ký thực tập tốt nghiệp.',
            major=self.major_ck,
            category=self.category,
            status='answered',
            is_public=True,
            views_count=120,
        )
        ans_ck = Answer.objects.create(
            question=q_ck,
            user=self.advisor,
            content='Đăng ký qua cổng thông tin khoa trước tuần 5.',
        )
        QuestionFeedback.objects.create(question=q_ck, user=self.student1, rating=5)
        QuestionFeedback.objects.create(question=self.public_q, user=self.student1, rating=2)
        AnswerVote.objects.create(answer=self.ans1, user=self.student2, value=1)

        search_url = reverse('search_questions')

        # 1. Lọc theo Khoa CNTT
        res_dept = self.client.get(search_url, {'department': self.dept_cntt.id})
        self.assertEqual(res_dept.status_code, 200)
        ids_dept = [q.id for q in res_dept.context['questions']]
        self.assertEqual(ids_dept, [self.public_q.id])

        # 2. Lọc theo mức đánh giá tối thiểu >= 4 sao (chỉ q_ck đạt 5 sao)
        res_rating = self.client.get(search_url, {'min_rating': '4'})
        self.assertEqual(res_rating.status_code, 200)
        ids_rating = [q.id for q in res_rating.context['questions']]
        self.assertEqual(ids_rating, [q_ck.id])

        # 3. Sắp xếp theo lượt xem giảm dần (views): q_ck (120) trước public_q (50)
        res_views = self.client.get(search_url, {'sort_by': 'views'})
        ids_views = [q.id for q in res_views.context['questions']]
        self.assertEqual(ids_views, [q_ck.id, self.public_q.id])

        # 4. Sắp xếp theo điểm hữu ích giảm dần (helpful): public_q (+1) trước q_ck (0)
        res_helpful = self.client.get(search_url, {'sort_by': 'helpful'})
        ids_helpful = [q.id for q in res_helpful.context['questions']]
        self.assertEqual(ids_helpful, [self.public_q.id, q_ck.id])

    def test_tc29_user_guide_and_contact_pages_footer_links(self):
        """
        [Test Case 29] - Kiểm tra 2 trang mới Hướng dẫn sử dụng (/huong-dan/) và Liên hệ (/lien-he/)
        """
        guide_url = reverse('user_guide')
        contact_url = reverse('contact')

        res_guide = self.client.get(guide_url)
        self.assertEqual(res_guide.status_code, 200)
        self.assertContains(res_guide, 'Hướng dẫn sử dụng Hệ thống Tư vấn Sinh viên')

        res_contact = self.client.get(contact_url)
        self.assertEqual(res_contact.status_code, 200)
        self.assertContains(res_contact, 'tuvan@hcmute.edu.vn')
        self.assertContains(res_contact, 'Khoa Công nghệ Thông tin')

        # Footer không còn link tĩnh '#' cho Hướng dẫn sử dụng / Liên hệ
        home_res = self.client.get(reverse('home'))
        self.assertContains(home_res, f'href="{guide_url}"')
        self.assertContains(home_res, f'href="{contact_url}"')

    def test_tc30_uat_page_response_time_sla(self):
        """
        [Test Case 30] - Đo thời gian phản hồi UAT từng trang trọng tâm (SLA < 1500ms)
        """
        import time
        self.client.force_login(self.student1)
        routes = [
            ('Trang chủ', reverse('home')),
            ('Tìm kiếm câu hỏi', reverse('search_questions')),
            ('Cẩm nang học đường', reverse('news:handbook')),
            ('Trợ lý AI Chatbot', reverse('chatbot:chat')),
            ('Hướng dẫn sử dụng', reverse('user_guide')),
            ('Liên hệ', reverse('contact')),
            ('Health Check', reverse('health_check')),
        ]
        for label, url in routes:
            t0 = time.perf_counter()
            res = self.client.get(url)
            elapsed_ms = (time.perf_counter() - t0) * 1000
            print(f"[UAT] {label} ({url}): {res.status_code} in {elapsed_ms:.1f}ms")
            self.assertEqual(res.status_code, 200, f"{label} ({url}) trả về {res.status_code}")
            self.assertLess(elapsed_ms, 1500.0, f"{label} ({url}) phản hồi quá chậm: {elapsed_ms:.1f}ms")
