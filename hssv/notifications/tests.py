from django.test import TestCase
from django.urls import reverse
from accounts.models import CustomUser
from admin_panel.models import AdvisorProfile
from questions.models import Department, Major, QuestionCategory, Question
from .models import Notification


class NotificationAndAnonymousFlowIntegrationTestCase(TestCase):
    """
    Bộ kiểm thử tự động Tuần 5 cho Thông báo & Luồng tích hợp Câu hỏi Ẩn danh:
    - TC-22: Lọc thông báo chưa đọc (?status=unread), API unread_count và đánh dấu đã đọc hàng loạt (chống IDOR).
    - TC-23: Integration Test toàn trình: Sinh viên đặt câu hỏi ẩn danh -> Cố vấn trả lời -> Thông báo realtime -> Đánh giá 5 sao.
    """

    def setUp(self):
        self.dept = Department.objects.create(name='Khoa Công nghệ Thông tin')
        self.major = Major.objects.create(name='Kỹ thuật Dữ liệu', department=self.dept)
        self.category = QuestionCategory.objects.create(name='Tư vấn tâm lý & học vụ')

        self.student = CustomUser.objects.create_user(
            username='sv_t5_int',
            password='Password123!',
            user_type='student',
            student_id='24810104',
            first_name='Tuấn',
            last_name='Phạm',
        )
        self.other_student = CustomUser.objects.create_user(
            username='sv_t5_other',
            password='Password123!',
            user_type='student',
        )
        self.advisor_user = CustomUser.objects.create_user(
            username='tvv_t5_int',
            password='Password123!',
            user_type='advisor',
            first_name='Nam',
            last_name='Thân',
        )
        self.advisor_profile = AdvisorProfile.objects.create(
            user=self.advisor_user,
            role='advisor',
            department=self.dept,
            academic_title='ThS',
        )

    def test_tc22_notification_unread_filter_and_bulk_mark_read(self):
        n1 = Notification.notify(recipient=self.student, actor=self.advisor_user, verb='Thông báo chưa đọc 1')
        n2 = Notification.notify(recipient=self.student, actor=self.advisor_user, verb='Thông báo chưa đọc 2')
        n3 = Notification.notify(recipient=self.student, actor=self.advisor_user, verb='Thông báo đã đọc')
        n3.is_read = True
        n3.save(update_fields=['is_read'])

        other_notif = Notification.notify(recipient=self.other_student, verb='Thông báo của người khác')

        self.client.force_login(self.student)

        # 1. API đếm số lượng chưa đọc == 2
        api_res = self.client.get(reverse('notifications:unread_count_api'))
        self.assertEqual(api_res.status_code, 200)
        self.assertEqual(api_res.json()['unread_count'], 2)

        # 2. Lọc ?status=unread chỉ hiển thị n1, n2
        unread_res = self.client.get(reverse('notifications:list'), {'status': 'unread'})
        self.assertEqual(unread_res.status_code, 200)
        self.assertEqual(unread_res.context['unread_count'], 2)
        self.assertEqual(len(unread_res.context['page_obj']), 2)

        # 3. Đánh dấu hàng loạt n1 và thử gửi kèm other_notif.id (IDOR test)
        bulk_res = self.client.post(
            reverse('notifications:mark_selected_as_read'),
            {'notif_ids': [str(n1.id), str(other_notif.id)]},
            HTTP_X_REQUESTED_WITH='XMLHttpRequest',
        )
        self.assertEqual(bulk_res.status_code, 200)
        self.assertEqual(bulk_res.json()['updated'], 1)

        n1.refresh_from_db()
        n2.refresh_from_db()
        other_notif.refresh_from_db()
        self.assertTrue(n1.is_read)
        self.assertFalse(n2.is_read)
        self.assertFalse(other_notif.is_read)

    def test_tc23_integration_anonymous_question_answer_notify_feedback(self):
        # Bước 1: Sinh viên đặt câu hỏi ẩn danh qua form
        self.client.force_login(self.student)
        ask_res = self.client.post(reverse('ask_question'), {
            'title': 'Cảnh báo học vụ mức 1 phải làm sao?',
            'content': 'Em bị rớt 2 môn học kỳ trước, em sợ bị đình chỉ.',
            'major': self.major.id,
            'category': self.category.id,
            'is_public': 'True',
            'is_anonymous': True,
        })
        self.assertEqual(ask_res.status_code, 302)
        question = Question.objects.get(title='Cảnh báo học vụ mức 1 phải làm sao?')
        self.assertTrue(question.is_anonymous)

        # Bước 2: Người dùng khác xem chi tiết -> chỉ thấy "Sinh viên ẩn danh"
        self.client.force_login(self.other_student)
        pub_res = self.client.get(reverse('question_detail', args=[question.id]))
        self.assertEqual(pub_res.context['author_display'], 'Sinh viên ẩn danh')

        # Bước 3: Cố vấn xem chi tiết (thấy tên thật + [Ẩn danh]) và trả lời qua admin_panel
        self.client.force_login(self.advisor_user)
        adv_detail = self.client.get(reverse('question_detail', args=[question.id]))
        self.assertIn('[Ẩn danh]', adv_detail.context['author_display'])

        ans_res = self.client.post(reverse('answer_question', args=[question.id]), {
            'content': 'Em cần đăng ký học lại ở học kỳ tới và gặp cố vấn để lập kế hoạch.',
        })
        self.assertEqual(ans_res.status_code, 302)

        question.refresh_from_db()
        self.assertEqual(question.status, 'answered')

        # Bước 4: Sinh viên nhận được thông báo chưa đọc, bấm đọc và gửi đánh giá 5 sao
        student_notif = Notification.objects.filter(recipient=self.student, is_read=False).first()
        self.assertIsNotNone(student_notif)

        self.client.force_login(self.student)
        read_res = self.client.get(reverse('notifications:mark_as_read', args=[student_notif.id]))
        self.assertEqual(read_res.status_code, 302)
        student_notif.refresh_from_db()
        self.assertTrue(student_notif.is_read)

        fb_res = self.client.post(reverse('submit_question_feedback', args=[question.id]), {
            'rating': 5,
            'comment': 'Thầy tư vấn rất tận tâm và kịp thời!',
        })
        self.assertEqual(fb_res.status_code, 302)

        # Cố vấn nhận được thông báo đánh giá 5★ từ sinh viên
        self.assertTrue(
            Notification.objects.filter(
                recipient=self.advisor_user,
                verb__icontains='5★',
            ).exists()
        )
