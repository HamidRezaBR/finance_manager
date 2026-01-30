import graphene
import graphql_jwt
import accounts.schema
import transactions.schema
import reports.schema

class Query(
    accounts.schema.Query,
    transactions.schema.Query,
    reports.schema.Query,
    graphene.ObjectType
):
    pass

class Mutation(
    accounts.schema.Mutation,
    transactions.schema.Mutation,
    reports.schema.Mutation,
    graphene.ObjectType
):
    token_auth = graphql_jwt.ObtainJSONWebToken.Field()
    verify_token = graphql_jwt.Verify.Field()
    refresh_token = graphql_jwt.Refresh.Field()

schema = graphene.Schema(query=Query, mutation=Mutation)