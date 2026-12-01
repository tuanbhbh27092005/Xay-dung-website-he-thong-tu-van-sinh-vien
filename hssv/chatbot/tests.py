from unittest.mock import patch
from django.test import TestCase
from django.urls import reverse
from accounts.models import CustomUser
from news.models import News
from questions.models import Question, Answer, QuestionCategory
from .models import ChatSession, ChatMessage, ContentReport
from .services import conversation


class ChatbotWeek5TestCase(TestCase):
    """
    Bộ kiểm thử tự động Tuần 5 cho phân hệ Chatbot AI & Kiểm duyệt:
    - TC-20: Đính kèm nguồn trích dẫn (Source Citations) từ Q&A và Cẩm nang học đường RAG.
    - TC-21: Tìm kiếm/lọc lịch sử hội thoại Chatbot và báo cáo nội dung vi phạm (ContentReport).
    """

    def setUp(self):
        self.user1 = CustomUser.objects.create_user(
            username='sv_chat_t5_1',
            password='Password123!',
            user_type='student',
            first_name='Tuấn',
            last_name='Phạm',
        )
        self.user2 = CustomUser.objects.create_user(
            username='sv_chat_t5_2',
            password='Password123!',
            user_type='student',
        )
        self.advisor = CustomUser.objects.create_user(
            username='tvv_chat_t5',
            password='Password123!',
            user_type='advisor',
        )

    @patch('chatbot.services.gemini_client.embed_text', return_value=[0.1] * 768)
    @patch('chatbot.services.gemini_client.chat_with_history', return_value='Theo quy chế đào tạo tín chỉ, sinh viên cần tích lũy đủ tín chỉ và chuẩn đầu ra.')
    @patch('chatbot.services.rag_service.search_qa_and_news')
    def test_tc20_rag_source_citations_attached(self, mock_rag, mock_chat, mock_embed):
        cat = QuestionCategory.objects.create(name='Quy chế')
        qa = Question.objects.create(
            user=self.user1,
            title='Điều kiện tốt nghiệp đại học chính quy',
            content='Em cần đạt chuẩn ngoại ngữ nào?',
            category=cat,
            status='answered',
            is_public=True,
        )
        Answer.objects.create(question=qa, user=self.advisor, content='TOEIC 550 trở lên.')
        handbook = News.objects.create(
            title='Cẩm nang xét tốt nghiệp HCMUTE',
            content='Hướng dẫn nộp chứng chỉ ngoại ngữ xét tốt nghiệp.',
            category='handbook',
            author=self.advisor,
            is_published=True,
        )

        mock_rag.return_value = {
            'qa': [(qa, 0.91)],
            'news': [(handbook, 0.85)],
        }

        session = ChatSession.objects.create(user=self.user1, state='chatting')
        outgoing = conversation._smart_answer(session, 'Điều kiện xét tốt nghiệp là gì?')

        # Tin nhắn đầu là câu trả lời text, tin nhắn thứ 2 phải chứa metadata type='citations'
        self.assertGreaterEqual(len(outgoing), 2)
        citation_metas = [meta for _, meta in outgoing if isinstance(meta, dict) and meta.get('type') == 'citations']
        self.assertEqual(len(citation_metas), 1)
        sources = citation_metas[0]['sources']
        self.assertEqual(len(sources), 2)
        self.assertEqual(sources[0]['source_type'], 'qa')
        self.assertEqual(sources[0]['similarity'], 91)
        self.assertEqual(sources[1]['source_type'], 'handbook')
        self.assertEqual(sources[1]['url'], handbook.get_absolute_url())

    def test_tc21_chatbot_history_filter_and_content_report(self):
        s_match = ChatSession.objects.create(
            user=self.user1,
            state='escalated',
            initial_question='Hỏi về học bổng khuyến khích học tập',
            escalated_to_advisor=True,
        )
        bot_msg = ChatMessage.objects.create(
            session=s_match,
            role='bot',
            content='Nội dung câu trả lời cần được kiểm tra lại.',
        )
        ChatSession.objects.create(
            user=self.user1,
            state='completed',
            initial_question='Hỏi về lịch thi cuối kỳ',
        )

        self.client.force_login(self.user1)

        # 1. Lọc lịch sử theo từ khóa 'học bổng' & state='escalated'
        res_hist = self.client.get(reverse('chatbot:history'), {'q': 'học bổng', 'state': 'escalated'})
        self.assertEqual(res_hist.status_code, 200)
        items = res_hist.context['items']
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]['session'].id, s_match.id)

        # 2. Gửi báo cáo ContentReport hợp lệ
        res_rep = self.client.post(
            reverse('chatbot:report_message', args=[bot_msg.id]),
            {'reason': 'Thông tin chưa cập nhật học kỳ mới'},
        )
        self.assertEqual(res_rep.status_code, 200)
        self.assertEqual(res_rep.json()['status'], 'ok')
        self.assertTrue(
            ContentReport.objects.filter(
                chat_message=bot_msg,
                reporter=self.user1,
                source='chat',
            ).exists()
        )

        # 3. user2 không được báo cáo tin nhắn thuộc phiên chat của user1 -> 403
        self.client.force_login(self.user2)
        res_forbidden = self.client.post(
            reverse('chatbot:report_message', args=[bot_msg.id]),
            {'reason': 'Báo cáo trái phép'},
        )
        self.assertEqual(res_forbidden.status_code, 403)
