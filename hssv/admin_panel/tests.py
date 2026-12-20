import json
from django.core.cache import cache
from django.db import connection
from django.test import TestCase, Client
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from accounts.models import CustomUser
from chatbot.models import ChatSession, ChatMessage, ContentReport
from news.models import News, Comment
from questions.models import Department, Major, QuestionCategory, Question
from .models import AdvisorProfile


class Week6PerformanceSecurityModerationTestCase(TestCase):
    """
    Bộ kiểm thử tự động Tuần 6 (Hiệu năng, Rate Limiting, Kiểm duyệt & Bảo mật):
    - TC-24: Tối ưu truy vấn N+1 trên trang chủ & Rate Limiting HTTP 429 cho API Chatbot.
    - TC-25: Tìm kiếm & xử lý hàng loạt báo cáo vi phạm (moderation_bulk_action).
    - TC-26: Kiểm thử bảo mật toàn hệ thống (CSRF 403, XSS Escaping, IDOR 403).
    """

    def setUp(self):
        cache.clear()
        self.dept = Department.objects.create(name='Khoa CNTT')
        self.major = Major.objects.create(name='Công nghệ Thông tin', department=self.dept)
        self.category = QuestionCategory.objects.create(name='Học vụ')

        self.student1 = CustomUser.objects.create_user(
            username='sv_t6_1',
            password='Password123!',
            user_type='student',
        )
        self.student2 = CustomUser.objects.create_user(
            username='sv_t6_2',
            password='Password123!',
            user_type='student',
        )
        self.advisor_user = CustomUser.objects.create_user(
            username='tvv_t6',
            password='Password123!',
            user_type='advisor',
        )
        AdvisorProfile.objects.create(
            user=self.advisor_user,
            role='advisor',
            department=self.dept,
        )

    def test_tc24_n_plus_1_optimization_and_rate_limiting(self):
        # 1. Tạo 5 câu hỏi đã trả lời để kiểm tra số lượng câu truy vấn SQL (không bị N+1)
        for i in range(5):
            Question.objects.create(
                user=self.student1,
                title=f'Câu hỏi tối ưu N+1 số {i}',
                content='Nội dung câu hỏi mẫu.',
                major=self.major,
                category=self.category,
                status='answered',
                is_public=True,
                views_count=10 + i,
            )

        with CaptureQueriesContext(connection) as ctx:
            res = self.client.get(reverse('home'))
        self.assertEqual(res.status_code, 200)
        # Nhờ select_related & prefetch_related, tổng query luôn ở mức thấp ổn định
        self.assertLessEqual(len(ctx), 15)

        # 2. Kiểm thử Rate Limiting cho API Chatbot (giới hạn 20 req / 60s)
        self.client.force_login(self.student1)
        send_url = reverse('chatbot:send_message')
        for _ in range(20):
            r = self.client.post(
                send_url,
                data=json.dumps({'text': 'xin chào'}),
                content_type='application/json',
            )
            self.assertEqual(r.status_code, 200)

        # Request thứ 21 trong cùng 60s phải bị chặn HTTP 429
        r_limited = self.client.post(
            send_url,
            data=json.dumps({'text': 'xin chào'}),
            content_type='application/json',
        )
        self.assertEqual(r_limited.status_code, 429)
        self.assertIn('quá nhanh', r_limited.json()['error'])

    def test_tc25_moderation_queue_search_and_bulk_action(self):
        news = News.objects.create(
            title='Thông báo lịch thi học kỳ',
            content='Nội dung thông báo.',
            category='school',
            author=self.advisor_user,
            is_published=True,
        )
        comment = Comment.objects.create(news=news, user=self.student1, content='Bình luận spam vi phạm')
        session = ChatSession.objects.create(user=self.student1, state='chatting')
        chat_msg = ChatMessage.objects.create(session=session, role='user', content='Tin nhắn vi phạm')

        rep1 = ContentReport.objects.create(
            source='comment',
            comment=comment,
            content_user=self.student1,
            snapshot_text='Bình luận spam vi phạm',
            reason='Ngôn từ không phù hợp',
        )
        rep2 = ContentReport.objects.create(
            source='chat',
            chat_message=chat_msg,
            content_user=self.student1,
            snapshot_text='Tin nhắn vi phạm',
            reason='Spam chatbot',
        )

        # Sinh viên thường không được vào moderation_queue
        self.client.force_login(self.student1)
        self.assertEqual(self.client.get(reverse('moderation_queue')).status_code, 302)

        # Cố vấn tìm kiếm ?q=Spam chatbot và xử lý ẩn hàng loạt
        self.client.force_login(self.advisor_user)
        search_res = self.client.get(reverse('moderation_queue'), {'status': 'pending', 'q': 'Spam chatbot'})
        self.assertEqual(search_res.status_code, 200)
        self.assertEqual(len(search_res.context['reports']), 1)

        bulk_res = self.client.post(reverse('moderation_bulk_action'), {
            'action': 'hidden',
            'report_ids': [str(rep1.id), str(rep2.id)],
        })
        self.assertEqual(bulk_res.status_code, 302)

        rep1.refresh_from_db()
        rep2.refresh_from_db()
        comment.refresh_from_db()
        self.assertEqual(rep1.status, 'hidden')
        self.assertEqual(rep2.status, 'hidden')
        self.assertTrue(comment.is_hidden)

    def test_tc26_security_csrf_xss_and_idor(self):
        # 1. CSRF: Client bật kiểm tra CSRF không gửi token phải bị chặn 403
        csrf_client = Client(enforce_csrf_checks=True)
        csrf_client.force_login(self.student1)
        csrf_res = csrf_client.post(reverse('ask_question'), {
            'title': 'Test CSRF',
            'content': 'Test',
        })
        self.assertEqual(csrf_res.status_code, 403)

        # 2. XSS: Script độc hại trong tiêu đề phải được escape an toàn khi render HTML
        xss_q = Question.objects.create(
            user=self.student1,
            title="<script>alert('xss')</script> Hỏi học phí",
            content="Nội dung bình thường",
            major=self.major,
            category=self.category,
            status='answered',
            is_public=True,
        )
        xss_res = self.client.get(reverse('question_detail', args=[xss_q.id]))
        self.assertEqual(xss_res.status_code, 200)
        self.assertNotContains(xss_res, "<script>alert('xss')</script>")
        self.assertContains(xss_res, "&lt;script&gt;alert(&#x27;xss&#x27;)&lt;/script&gt;")

        # 3. IDOR: student2 không thể xem câu hỏi riêng tư (is_public=False) của student1
        priv_q = Question.objects.create(
            user=self.student1,
            title='Câu hỏi riêng tư bảo mật',
            content='Thông tin cá nhân nhạy cảm.',
            major=self.major,
            category=self.category,
            is_public=False,
        )
        self.client.force_login(self.student2)
        idor_res = self.client.get(reverse('question_detail', args=[priv_q.id]))
        self.assertEqual(idor_res.status_code, 403)

    def test_tc31_seed_defense_demo_idempotency(self):
        """
        [Test Case 31] - Kiểm thử lệnh seed_defense_demo nạp dữ liệu mẫu an toàn (idempotent)
        """
        from io import StringIO
        from django.core.management import call_command
        from appointments.models import AdvisorSchedule

        out1 = StringIO()
        call_command('seed_defense_demo', stdout=out1)
        self.assertIn('Hoan tat seed_defense_demo', out1.getvalue())
        self.assertEqual(News.objects.filter(category='handbook').count(), 2)
        self.assertGreaterEqual(AdvisorSchedule.objects.count(), 2)

        # Chạy lần 2 không được nhân bản dữ liệu
        out2 = StringIO()
        call_command('seed_defense_demo', stdout=out2)
        self.assertEqual(News.objects.filter(category='handbook').count(), 2)

    def test_tc32_regression_secondary_screens_dark_mode_and_responsive(self):
        """
        [Test Case 32] - Regression Test toàn bộ màn hình phụ (Dark Mode, Responsive & phân quyền)
        """
        # Guest truy cập các trang public chính và phụ đều ổn định
        for url_name in ('home', 'news:list', 'news:handbook', 'search_questions', 'advisor_list', 'user_guide', 'contact'):
            res = self.client.get(reverse(url_name))
            self.assertEqual(res.status_code, 200)
            self.assertContains(res, 'id="theme-toggle"')

        # Sinh viên đăng nhập xem lịch sử chat, thông báo, đặt lịch 1-1
        self.client.force_login(self.student1)
        for url_name in ('chatbot:chat', 'chatbot:history', 'notifications:list', 'appointments:advisor_list'):
            res = self.client.get(reverse(url_name))
            self.assertEqual(res.status_code, 200)

        # Cố vấn đăng nhập xem dashboard quản trị & moderation queue
        self.client.force_login(self.advisor_user)
        for url_name in ('admin_dashboard', 'moderation_queue', 'manage_questions'):
            res = self.client.get(reverse(url_name))
            self.assertEqual(res.status_code, 200)

    def test_tc33_final_security_permission_matrix_and_env_config(self):
        """
        [Test Case 33] - Kiểm chứng ma trận phân quyền 4 vai trò và cấu hình bảo mật Production
        """
        from pathlib import Path
        from django.conf import settings

        # 1. Không hardcode GEMINI_API_KEY hay SECRET_KEY yếu cố định trong settings.py
        settings_src = Path(settings.BASE_DIR / 'tuvansinhvien' / 'settings.py').read_text(encoding='utf-8')
        self.assertNotIn('AIzaSy', settings_src)
        self.assertIn("os.environ.get('GEMINI_API_KEY'", settings_src)

        # 2. Ma trận phân quyền trên /stats/ và /stats/export/csv/:
        # Guest & Student & Advisor (role='advisor') đều không được vào /stats/ hoặc export CSV
        self.client.logout()
        self.assertEqual(self.client.get(reverse('statistics_dashboard')).status_code, 302)

        self.client.force_login(self.student1)
        self.assertEqual(self.client.get(reverse('statistics_dashboard')).status_code, 302)
        self.assertEqual(self.client.get(reverse('export_stats_csv')).status_code, 302)

        self.client.force_login(self.advisor_user)
        self.assertEqual(self.client.get(reverse('statistics_dashboard')).status_code, 302)
        self.assertEqual(self.client.get(reverse('export_stats_csv')).status_code, 302)

    def test_tc34_demo_script_three_roles_end_to_end(self):
        """
        [Test Case 34] - Kiểm chứng tự động kịch bản Demo 3 vai trò (Sinh viên, Cố vấn, Admin)
        """
        admin_user = CustomUser.objects.create_user(
            username='admin_demo_t9',
            password='Password123!',
            user_type='advisor',
        )
        AdvisorProfile.objects.create(user=admin_user, role='admin', department=self.dept)

        # Vai trò 1: Sinh viên truy cập các màn hình trọng tâm
        self.client.force_login(self.student1)
        for url_name in ('home', 'search_questions', 'news:handbook', 'chatbot:chat', 'appointments:advisor_list', 'notifications:list'):
            self.assertEqual(self.client.get(reverse(url_name)).status_code, 200)

        # Vai trò 2: Cố vấn truy cập Admin Panel & Moderation Queue
        self.client.force_login(self.advisor_user)
        for url_name in ('admin_dashboard', 'manage_questions', 'moderation_queue'):
            self.assertEqual(self.client.get(reverse(url_name)).status_code, 200)

        # Vai trò 3: Admin truy cập Stats Dashboard, Export CSV và Health Check
        self.client.force_login(admin_user)
        self.assertEqual(self.client.get(reverse('statistics_dashboard')).status_code, 200)
        self.assertEqual(self.client.get(reverse('export_stats_csv')).status_code, 200)
        self.assertEqual(self.client.get(reverse('health_check')).status_code, 200)
