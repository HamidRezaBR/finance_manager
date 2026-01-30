import graphene
from graphene_django import DjangoObjectType
from graphql_jwt.decorators import login_required
from django.db.models import Sum
from datetime import datetime, timedelta
from transactions.models import Transaction
from .models import FinancialReport


class FinancialReportType(DjangoObjectType):
    class Meta:
        model = FinancialReport
        fields = '__all__'


class GenerateReport(graphene.Mutation):
    report = graphene.Field(FinancialReportType)

    class Arguments:
        report_type = graphene.String(required=True)
        period_start = graphene.Date(required=True)
        period_end = graphene.Date(required=True)

    @login_required
    def mutate(self, info, report_type, period_start, period_end):
        user = info.context.user

        transactions = Transaction.objects.filter(
            user=user,
            date__gte=period_start,
            date__lte=period_end
        )

        total_income = transactions.filter(transaction_type='INCOME').aggregate(
            total=Sum('amount')
        )['total'] or 0

        total_expense = transactions.filter(transaction_type='EXPENSE').aggregate(
            total=Sum('amount')
        )['total'] or 0

        net_balance = total_income - total_expense

        report = FinancialReport(
            user=user,
            report_type=report_type,
            period_start=period_start,
            period_end=period_end,
            total_income=total_income,
            total_expense=total_expense,
            net_balance=net_balance
        )
        report.save()

        return GenerateReport(report=report)


class Query(graphene.ObjectType):
    reports = graphene.List(FinancialReportType)
    monthly_summary = graphene.JSONString()
    category_analysis = graphene.JSONString()

    @login_required
    def resolve_reports(self, info):
        user = info.context.user
        return FinancialReport.objects.filter(user=user).order_by('-created_at')

    @login_required
    def resolve_monthly_summary(self, info):
        user = info.context.user
        today = datetime.now()
        first_day = today.replace(day=1)

        current_month = Transaction.objects.filter(
            user=user,
            date__gte=first_day
        )

        last_month_end = first_day - timedelta(days=1)
        last_month_start = last_month_end.replace(day=1)

        last_month = Transaction.objects.filter(
            user=user,
            date__gte=last_month_start,
            date__lte=last_month_end
        )

        current_income = current_month.filter(transaction_type='INCOME').aggregate(
            total=Sum('amount')
        )['total'] or 0

        current_expense = current_month.filter(transaction_type='EXPENSE').aggregate(
            total=Sum('amount')
        )['total'] or 0

        last_income = last_month.filter(transaction_type='INCOME').aggregate(
            total=Sum('amount')
        )['total'] or 0

        last_expense = last_month.filter(transaction_type='EXPENSE').aggregate(
            total=Sum('amount')
        )['total'] or 0

        return {
            'current_month': {
                'income': float(current_income),
                'expense': float(current_expense),
                'net': float(current_income - current_expense)
            },
            'last_month': {
                'income': float(last_income),
                'expense': float(last_expense),
                'net': float(last_income - last_expense)
            }
        }

    @login_required
    def resolve_category_analysis(self, info):
        user = info.context.user

        expense_by_category = {}
        transactions = Transaction.objects.filter(
            user=user,
            transaction_type='EXPENSE'
        )

        for transaction in transactions:
            if transaction.category:
                cat_name = transaction.category.name
                if cat_name not in expense_by_category:
                    expense_by_category[cat_name] = 0
                expense_by_category[cat_name] += float(transaction.amount)

        income_by_category = {}
        transactions = Transaction.objects.filter(
            user=user,
            transaction_type='INCOME'
        )

        for transaction in transactions:
            if transaction.category:
                cat_name = transaction.category.name
                if cat_name not in income_by_category:
                    income_by_category[cat_name] = 0
                income_by_category[cat_name] += float(transaction.amount)

        return {
            'expenses_by_category': expense_by_category,
            'income_by_category': income_by_category
        }


class Mutation(graphene.ObjectType):
    generate_report = GenerateReport.Field()