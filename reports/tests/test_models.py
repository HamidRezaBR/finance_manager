import pytest
from datetime import date
from django.contrib.auth import get_user_model
from mixer.backend.django import mixer
from reports.models import FinancialReport

User = get_user_model()


@pytest.mark.django_db
class TestFinancialReportModel:

    def test_create_report(self):
        """تست ایجاد گزارش مالی"""
        user = mixer.blend(User, username='reportuser')

        report = FinancialReport.objects.create(
            user=user,
            report_type='ماهانه',
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31),
            total_income=5000000,
            total_expense=3500000,
            net_balance=1500000
        )

        assert report.user == user
        assert report.report_type == 'ماهانه'
        assert report.total_income == 5000000
        assert report.total_expense == 3500000
        assert report.net_balance == 1500000

    def test_report_str(self):
        """تست نمایش رشته گزارش"""
        user = mixer.blend(User, username='user1')
        report = mixer.blend(
            FinancialReport,
            user=user,
            report_type='ماهانه',
            period_start=date(2024, 1, 1),
            period_end=date(2024, 1, 31)
        )

        assert 'user1' in str(report)
        assert 'ماهانه' in str(report)