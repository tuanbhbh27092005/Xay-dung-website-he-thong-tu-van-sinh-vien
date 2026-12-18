"""
Management command: Chuẩn hóa dữ liệu mẫu phục vụ Demo Bảo vệ (Cẩm nang học đường, Q&A & Lịch trực Cố vấn 1-1).
(Tuần 8: Phạm Hoàng Thái Tuấn chuẩn hóa dữ liệu mẫu demo).

Sử dụng:
    python manage.py seed_defense_demo
"""
from datetime import time
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from django.db import transaction

from admin_panel.models import AdvisorProfile
from appointments.models import AdvisorSchedule
from news.models import News
from questions.models import Department, Major, QuestionCategory, Question, Answer

User = get_user_model()


HANDBOOK_ARTICLES = [
    {
        'title': 'Cẩm nang Quy chế Đào tạo Tín chỉ & Cảnh báo Học vụ HCMUTE',
        'summary': 'Tổng hợp quy định đăng ký tín chỉ, ngưỡng điểm trung bình tích lũy và điều kiện tránh cảnh báo học vụ.',
        'content': (
            'Sinh viên đại học chính quy cần duy trì điểm trung bình học kỳ đạt ngưỡng quy định của trường. '
            'Mỗi học kỳ chính đăng ký tối thiểu 14 tín chỉ và tối đa 25 tín chỉ theo lộ trình ngành.'
        ),
    },
    {
        'title': 'Cẩm nang Chuẩn đầu ra Ngoại ngữ & Điều kiện Xét Tốt nghiệp',
        'summary': 'Hướng dẫn nộp chứng chỉ tiếng Anh (TOEIC/IELTS) và kiểm tra điều kiện tốt nghiệp đúng hạn.',
        'content': (
            'Sinh viên cần hoàn thành đủ số tín chỉ chương trình đào tạo, đạt chuẩn đầu ra ngoại ngữ '
            'và giáo dục quốc phòng - thể chất trước kỳ xét tốt nghiệp.'
        ),
    },
]

DEMO_QA = [
    {
        'title': 'Thủ tục đăng ký học phần cải thiện điểm tại HCMUTE',
        'content': 'Em muốn học lại môn có điểm D để cải thiện GPA thì đăng ký vào thời điểm nào?',
        'answer': 'Sinh viên đăng ký học cải thiện trực tiếp trên cổng đào tạo trong đợt đăng ký môn học chính hoặc học kỳ hè.',
    },
    {
        'title': 'Điều kiện xét học bổng khuyến khích học tập theo học kỳ',
        'content': 'Điểm trung bình và điểm rèn luyện cần đạt bao nhiêu để được xét học bổng?',
        'answer': 'Sinh viên cần đạt điểm trung bình học kỳ từ Khá/Giỏi trở lên, điểm rèn luyện từ Tốt và hoàn thành đủ số tín chỉ quy định.',
    },
]


class Command(BaseCommand):
    help = "Nạp dữ liệu mẫu chuẩn hóa cho Cẩm nang học đường, Q&A và lịch trực Cố vấn phục vụ demo bảo vệ."

    @transaction.atomic
    def handle(self, *args, **options):
        dept, _ = Department.objects.get_or_create(
            name='Khoa Công nghệ Thông tin',
            defaults={'description': 'Đơn vị đào tạo nhóm ngành CNTT, KTPM, ATTT và KHDL.'},
        )
        major, _ = Major.objects.get_or_create(
            name='Kỹ thuật Phần mềm',
            department=dept,
            defaults={'description': 'Ngành Kỹ thuật Phần mềm'},
        )
        category, _ = QuestionCategory.objects.get_or_create(
            name='Quy chế đào tạo',
            defaults={'description': 'Quy định học vụ, tín chỉ và tốt nghiệp'},
        )

        advisor_user, created = User.objects.get_or_create(
            username='covan_demo_cntt',
            defaults={
                'user_type': 'advisor',
                'first_name': 'Tuấn',
                'last_name': 'Phạm Hoàng Thái',
                'email': '24810104@student.hcmute.edu.vn',
            },
        )
        if created:
            advisor_user.set_password('DemoAdvisor123!')
            advisor_user.save()

        advisor_profile, _ = AdvisorProfile.objects.get_or_create(
            user=advisor_user,
            defaults={
                'role': 'advisor',
                'department': dept,
                'academic_title': 'ThS',
                'position': 'Cố vấn học tập Khoa CNTT',
            },
        )

        student_user, s_created = User.objects.get_or_create(
            username='sinhvien_demo',
            defaults={
                'user_type': 'student',
                'student_id': '24810090',
                'first_name': 'Nam',
                'last_name': 'Thân Thành',
                'email': '24810090@student.hcmute.edu.vn',
            },
        )
        if s_created:
            student_user.set_password('DemoStudent123!')
            student_user.save()

        created_handbook = 0
        for item in HANDBOOK_ARTICLES:
            _, is_new = News.objects.get_or_create(
                title=item['title'],
                defaults={
                    'summary': item['summary'],
                    'content': item['content'],
                    'category': 'handbook',
                    'department': dept,
                    'author': advisor_user,
                    'is_published': True,
                    'is_featured': True,
                },
            )
            if is_new:
                created_handbook += 1

        created_qa = 0
        for qa in DEMO_QA:
            q_obj, q_new = Question.objects.get_or_create(
                title=qa['title'],
                defaults={
                    'user': student_user,
                    'content': qa['content'],
                    'major': major,
                    'category': category,
                    'status': 'answered',
                    'is_public': True,
                    'views_count': 25,
                },
            )
            if q_new:
                created_qa += 1
            if not q_obj.answers.exists():
                Answer.objects.create(
                    question=q_obj,
                    user=advisor_user,
                    content=qa['answer'],
                )

        # Lịch trực Cố vấn 1-1 cố định Thứ Hai & Thứ Tư (08:00 - 11:00)
        created_sched = 0
        for day in (0, 2):
            _, sched_new = AdvisorSchedule.objects.get_or_create(
                advisor=advisor_profile,
                day_of_week=day,
                start_time=time(8, 0),
                end_time=time(11, 0),
                defaults={
                    'slot_duration': 30,
                    'is_active': True,
                    'note': 'Văn phòng Khoa CNTT (Phòng A1-203) hoặc trực tuyến',
                },
            )
            if sched_new:
                created_sched += 1

        self.stdout.write(self.style.SUCCESS(
            f"Hoan tat seed_defense_demo: +{created_handbook} cam nang, +{created_qa} Q&A, +{created_sched} lich truc co van."
        ))
