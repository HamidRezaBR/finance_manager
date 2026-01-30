import pytest
from datetime import date, timedelta
from django.contrib.auth import get_user_model
from mixer.backend.django import mixer
from graphene.test import Client
from finance_manager.schema import schema

User = get_user_model()


@pytest.mark.django_db
class TestIntegration:

    @pytest.fixture
    def client(self):
        return Client(schema)

    @pytest.fixture
    def test_user(self):
        return mixer.blend(User, username='integration_user')

    def test_complete_user_journey(self, client, test_user):
        """تست کامل سفر کاربر"""
        # 1. ایجاد دسته‌بندی
        create_category = '''
            mutation {
                createCategory(name: "حقوق", isIncome: true) {
                    category {
                        id
                        name
                    }
                }
            }
        '''

        cat_result = client.execute(create_category, context_value=test_user)
        category_id = cat_result['data']['createCategory']['category']['id']

        # 2. ایجاد تراکنش درآمد
        create_income = '''
            mutation {
                createTransaction(
                    amount: 5000000
                    transactionType: "INCOME"
                    date: "%s"
                    description: "حقوق ماهیانه"
                    categoryId: "%s"
                ) {
                    transaction {
                        id
                        amount
                    }
                }
            }
        ''' % (date.today().isoformat(), category_id)

        income_result = client.execute(create_income, context_value=test_user)
        assert income_result['data']['createTransaction']['transaction']['amount'] == 5000000

        # 3. ایجاد تراکنش هزینه
        create_expense = '''
            mutation {
                createTransaction(
                    amount: 2000000
                    transactionType: "EXPENSE"
                    date: "%s"
                    description: "خرید"
                ) {
                    transaction {
                        id
                        amount
                    }
                }
            }
        ''' % date.today().isoformat()

        expense_result = client.execute(create_expense, context_value=test_user)

        # 4. مشاهده تراکنش‌ها
        get_transactions = '''
            query {
                transactions {
                    id
                    amount
                    transactionType
                }
            }
        '''

        transactions_result = client.execute(get_transactions, context_value=test_user)
        assert len(transactions_result['data']['transactions']) == 2

        # 5. مشاهده خلاصه
        get_summary = '''
            query {
                transactionSummary
            }
        '''

        summary_result = client.execute(get_summary, context_value=test_user)
        summary = summary_result['data']['transactionSummary']
        assert summary['total_income'] == 5000000.0
        assert summary['total_expense'] == 2000000.0
        assert summary['net_balance'] == 3000000.0

        # 6. ایجاد گزارش
        start_date = date.today() - timedelta(days=30)
        end_date = date.today()

        generate_report = '''
            mutation {
                generateReport(
                    reportType: "ماهانه",
                    periodStart: "%s",
                    periodEnd: "%s"
                ) {
                    report {
                        reportType
                        netBalance
                    }
                }
            }
        ''' % (start_date.isoformat(), end_date.isoformat())

        report_result = client.execute(generate_report, context_value=test_user)
        assert report_result['data']['generateReport']['report']['netBalance'] == 3000000.0