# API Gateway -> plotting Lambda

from constructs import Construct
from aws_cdk import (
    Stack,
    CfnOutput,
    aws_apigateway as apigw,
    aws_lambda as _lambda,
)

class ApiStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, *, plotting_lambda: _lambda.IFunction, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        # REST API: GET / -> plotting lambda
        self.api = apigw.LambdaRestApi(
            self,
            "PlotApi",
            handler=plotting_lambda,
            proxy=False,
            deploy_options=apigw.StageOptions(stage_name="prod"),
        )

        self.api.root.add_method("GET")

        self.api_url_output = CfnOutput(self, "ApiInvokeUrl", value=self.api.url)