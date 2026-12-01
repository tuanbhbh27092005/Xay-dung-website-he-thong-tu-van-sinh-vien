from unittest.mock import patch
from django.test import TestCase
from django.urls import reverse
from accounts.models import CustomUser
from chatbot.models import NewsEmbedding
from .models import News


class HandbookRAGAndAccessibilityTestCase(TestCase):
    """
    Bộ kiểm thử tự động Tuần 4 cho phân hệ Cẩm nang RAG & Giao diện Dark Mode / Accessibility:
    - TC-18: Tạo bài Cẩm nang học đường tự động đồng bộ vector NewsEmbedding và hiển thị ở /news/cam-nang/.
    - TC-19: Kiểm tra nút chuyển đổi Dark/Light Mode (#theme-toggle), skip-link và ARIA landmarks.
    """

    def setUp(self):
        self.advisor = CustomUser.objects.create_user(
            username='tvv_news_tuan4',
            password='Password123!',
            user_type='advisor',
            first_name='Nam',
            last_name='Thân',
        )

    @patch('chatbot.services.gemini_client.embed_text', return_value=[0.05] * 768)
    def test_tc18_handbook_category_and_rag_indexing(self, mock_embed):
        handbook_article = News.objects.create(
            title='Cẩm nang đăng ký học phần tín chỉ HCMUTE',
            summary='Hướng dẫn quy trình đăng ký môn học và hủy học phần đúng hạn.',
            content='Sinh viên đăng nhập cổng thông tin đào tạo để đăng ký tín chỉ theo lịch khoa.',
            category='handbook',
            author=self.advisor,
            is_published=True,
        )

        # Signal reindex_on_news_save tự động tạo NewsEmbedding cho bài handbook
        self.assertTrue(NewsEmbedding.objects.filter(news=handbook_article).exists())
        handbook_article.refresh_from_db()
        self.assertTrue(handbook_article.is_rag_indexed)

        # Truy cập trang /news/cam-nang/
        res = self.client.get(reverse('news:handbook'))
        self.assertEqual(res.status_code, 200)
        self.assertContains(res, 'Cẩm nang học đường')
        self.assertContains(res, handbook_article.title)
        self.assertContains(res, 'RAG')

        # Truy cập trang chi tiết thấy badge đồng bộ tri thức AI RAG
        detail_res = self.client.get(handbook_article.get_absolute_url())
        self.assertEqual(detail_res.status_code, 200)
        self.assertContains(detail_res, 'Đã đồng bộ tri thức AI RAG')

    def test_tc19_dark_mode_and_accessibility_landmarks(self):
        for url_name in ('home', 'news:handbook', 'search_questions'):
            res = self.client.get(reverse(url_name))
            self.assertEqual(res.status_code, 200)
            self.assertContains(res, 'id="theme-toggle"')
            self.assertContains(res, 'aria-label="Chuyển đổi giao diện Sáng/Tối"')
            self.assertContains(res, 'class="skip-link"')
            self.assertContains(res, 'id="main-content"')
            self.assertContains(res, 'hcmute_theme')
