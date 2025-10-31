from constructs import Construct
from aws_cdk import (
    Stack,
    Duration,
    CfnOutput,
    aws_iam as iam,
    aws_lambda as _lambda,
    aws_s3 as s3,
    aws_dynamodb as dynamodb,
    aws_events as events,
    aws_events_targets as targets,
)

class LambdaStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, *, bucket: s3.Bucket, table: dynamodb.Table, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        self.bucket = bucket
        self.table = table

        runtime = _lambda.Runtime.PYTHON_3_9

        # Size tracking Lambda
        self.size_tracking_lambda = _lambda.Function(
            self,
            "SizeTrackingLambda",
            runtime=runtime,
            handler="size_tracking.lambda_handler",
            code=_lambda.Code.from_asset("lambda"),
            timeout=Duration.seconds(60),
            environment={
                "BUCKET_NAME": self.bucket.bucket_name,
                "TABLE_NAME": self.table.table_name,
            },
        )

        # Permissions: ListBucket for S3, write to DynamoDB
        self.size_tracking_lambda.add_to_role_policy(
            iam.PolicyStatement(
                actions=["s3:ListBucket"],
                resources=[self.bucket.bucket_arn],
            )
        )
        self.table.grant_write_data(self.size_tracking_lambda)

        # EventBridge rule: trigger on S3 object created/deleted for this bucket
        events.Rule(
            self,
            "S3EventsToSizeTracking",
            event_pattern=events.EventPattern(
                source=["aws.s3"],
                detail_type=["Object Created", "Object Deleted"],
                detail={"bucket": {"name": [self.bucket.bucket_name]}},
            ),
            targets=[targets.LambdaFunction(self.size_tracking_lambda)],
        )

        # Plotting Lambda (requires matplotlib layer if provided)
        layers = []
        layer_arn = self.node.try_get_context("matplotlib_layer_arn")
        if layer_arn:
            layers.append(_lambda.LayerVersion.from_layer_version_arn(self, "MatplotlibLayer", layer_arn))

        self.plotting_lambda = _lambda.Function(
            self,
            "PlottingLambda",
            runtime=runtime,
            handler="plotting.lambda_handler",
            code=_lambda.Code.from_asset("lambda"),
            timeout=Duration.seconds(120),
            memory_size=1024,
            environment={
                "BUCKET_NAME": self.bucket.bucket_name,
                "TABLE_NAME": self.table.table_name,
            },
            layers=layers if layers else None,
        )

        # Permissions: read DynamoDB, put object to S3
        self.table.grant_read_data(self.plotting_lambda)
        self.plotting_lambda.add_to_role_policy(
            iam.PolicyStatement(
                actions=["s3:PutObject"],
                resources=[f"{self.bucket.bucket_arn}/*"],
            )
        )

        # Driver Lambda (S3 put/delete, and trigger plotting via API or direct invoke)
        self.driver_lambda = _lambda.Function(
            self,
            "DriverLambda",
            runtime=runtime,
            handler="driver.lambda_handler",
            code=_lambda.Code.from_asset("lambda"),
            timeout=Duration.seconds(60),
            environment={
                "BUCKET_NAME": self.bucket.bucket_name,
                "PLOT_LAMBDA_NAME": self.plotting_lambda.function_name,
                # PLOT_API_URL 将在后续（ApiStack）生成后以输出传递（可选）
            },
        )

        # Permissions: S3 put/delete and invoke plotting Lambda
        self.driver_lambda.add_to_role_policy(
            iam.PolicyStatement(
                actions=["s3:PutObject", "s3:DeleteObject"],
                resources=[f"{self.bucket.bucket_arn}/*"],
            )
        )
        self.plotting_lambda.grant_invoke(self.driver_lambda)

        CfnOutput(self, "DriverLambdaName", value=self.driver_lambda.function_name)

    def add_driver_api_url_output(self, api_url_output: CfnOutput | None):
        # 仅在 ApiStack 可用时暴露该输出，供你部署后查看；Driver 代码会从 env 读取，如果没配，将自动降级为直接 Invoke
        if api_url_output is not None:
            CfnOutput(self, "PlotApiUrl", value=api_url_output.value)