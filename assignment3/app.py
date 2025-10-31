#!/usr/bin/env python3
import aws_cdk as cdk
from stacks.storage_stack import StorageStack
from stacks.lambda_stack import LambdaStack
from stacks.api_stack import ApiStack

app = cdk.App()

# Allow overriding via context to avoid hardcoding
stack_env = cdk.Environment(
    account=app.node.try_get_context("account"),
    region=app.node.try_get_context("region") or "us-east-1"
)

storage_stack = StorageStack(app, "StorageStack", env=stack_env)

lambda_stack = LambdaStack(
    app,
    "LambdaStack",
    bucket=storage_stack.bucket,
    table=storage_stack.table,
    env=stack_env,
)

api_stack = ApiStack(
    app,
    "ApiStack",
    plotting_lambda=lambda_stack.plotting_lambda,
    env=stack_env,
)

# API URL is handled within ApiStack to avoid cross-stack cycles

cdk.Tags.of(app).add("Project", "Assignment3-CDK")

app.synth()