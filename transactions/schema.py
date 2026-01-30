import graphene
from graphene_django import DjangoObjectType
from graphql_jwt.decorators import login_required
from django.db.models import Sum
from .models import Transaction, Category


class CategoryType(DjangoObjectType):
    class Meta:
        model = Category
        fields = '__all__'


class TransactionType(DjangoObjectType):
    class Meta:
        model = Transaction
        fields = '__all__'


class CreateCategory(graphene.Mutation):
    category = graphene.Field(CategoryType)

    class Arguments:
        name = graphene.String(required=True)
        description = graphene.String()
        is_income = graphene.Boolean(default_value=False)

    @login_required
    def mutate(self, info, name, description=None, is_income=False):
        category = Category(
            name=name,
            description=description,
            is_income=is_income
        )
        category.save()
        return CreateCategory(category=category)


class CreateTransaction(graphene.Mutation):
    transaction = graphene.Field(TransactionType)

    class Arguments:
        amount = graphene.Decimal(required=True)
        transaction_type = graphene.String(required=True)
        description = graphene.String()
        date = graphene.Date(required=True)
        category_id = graphene.ID()

    @login_required
    def mutate(self, info, amount, transaction_type, date, description=None, category_id=None):
        user = info.context.user

        category = None
        if category_id:
            try:
                category = Category.objects.get(id=category_id)
            except Category.DoesNotExist:
                pass

        transaction = Transaction(
            user=user,
            amount=amount,
            transaction_type=transaction_type,
            description=description,
            date=date,
            category=category
        )
        transaction.save()

        if transaction_type == 'INCOME':
            user.balance += amount
        else:
            user.balance -= amount
        user.save()

        return CreateTransaction(transaction=transaction)


class Query(graphene.ObjectType):
    categories = graphene.List(CategoryType)
    transactions = graphene.List(
        TransactionType,
        start_date=graphene.Date(),
        end_date=graphene.Date(),
        transaction_type=graphene.String()
    )
    transaction_summary = graphene.JSONString()

    @login_required
    def resolve_categories(self, info):
        return Category.objects.all()

    @login_required
    def resolve_transactions(self, info, start_date=None, end_date=None, transaction_type=None):
        user = info.context.user
        queryset = Transaction.objects.filter(user=user)

        if start_date:
            queryset = queryset.filter(date__gte=start_date)
        if end_date:
            queryset = queryset.filter(date__lte=end_date)
        if transaction_type:
            queryset = queryset.filter(transaction_type=transaction_type)

        return queryset.order_by('-date')

    @login_required
    def resolve_transaction_summary(self, info):
        user = info.context.user
        transactions = Transaction.objects.filter(user=user)

        total_income = transactions.filter(transaction_type='INCOME').aggregate(
            total=Sum('amount')
        )['total'] or 0

        total_expense = transactions.filter(transaction_type='EXPENSE').aggregate(
            total=Sum('amount')
        )['total'] or 0

        return {
            'total_income': float(total_income),
            'total_expense': float(total_expense),
            'net_balance': float(total_income - total_expense),
            'current_balance': float(user.balance)
        }


class Mutation(graphene.ObjectType):
    create_category = CreateCategory.Field()
    create_transaction = CreateTransaction.Field()