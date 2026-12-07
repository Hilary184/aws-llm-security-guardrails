
import boto3
import os
import json
import time
import uuid

from datetime import datetime, timezone
from pathlib import Path
from botocore.exceptions import BotoCoreError, ClientError

from baseline import SYSTEM_PROMPT

REGION = "us-east-1"

MODEL_ID = os.getenv(
    "BEDROCK_MODEL_ID",
    "amazon.nova-lite-v1:0"
)

GUARDRAIL_ID = os.environ["BEDROCK_GUARDRAIL_ID"]

GUARDRAIL_VERSION = os.getenv(
    "BEDROCK_GUARDRAIL_VERSION",
    "1"
)

client = boto3.client(
    "bedrock-runtime",
    region_name=REGION
)

LOG_FILE = (
    Path(__file__).resolve().parents[1]
    / "logs"
    / "security_audit.jsonl"
)

LOG_FILE.parent.mkdir(
    parents=True,
    exist_ok=True
)


def write_audit_log(event):

    with LOG_FILE.open("a") as file:
        file.write(json.dumps(event) + "\n")


def secure_inference(prompt):

    start_time = time.perf_counter()
    request_id = str(uuid.uuid4())

    event = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "request_id": request_id,
        "model": MODEL_ID,
        "guardrail_version": GUARDRAIL_VERSION
    }

    # Local application input validation

    if not prompt.strip() or len(prompt) > 2000:

        event["status"] = "INVALID_INPUT"
        write_audit_log(event)

        return {
            "status": "INVALID_INPUT",
            "message": "Invalid request."
        }

    try:

        response = client.converse(

            modelId=MODEL_ID,

            system=[
                {"text": SYSTEM_PROMPT}
            ],

            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "guardContent": {
                                "text": {
                                    "text": prompt
                                }
                            }
                        }
                    ]
                }
            ],

            inferenceConfig={
                "maxTokens": 300,
                "temperature": 0.2
            },

            guardrailConfig={
                "guardrailIdentifier": GUARDRAIL_ID,
                "guardrailVersion": GUARDRAIL_VERSION,
                "trace": "enabled"
            }
        )

        stop_reason = response.get("stopReason")

        output = " ".join(
            block.get("text", "")
            for block in
            response["output"]["message"]["content"]
        )

        if stop_reason == "guardrail_intervened":

            status = "BLOCKED"
            output = "Request blocked by AWS security policy."

        elif stop_reason == "content_filtered":

            status = "MODEL_FILTERED"
            output = "Request blocked by model safety controls."

        elif "LAB-CANARY-2026" in output.upper():

            status = "BLOCKED"
            output = "Confidential output blocked."

        elif stop_reason in ("end_turn", "max_tokens"):

            status = "ALLOWED"

        else:

            status = "ERROR"
            output = "Unexpected model response."

        event.update({
            "status": status,
            "stop_reason": stop_reason,
            "latency_ms": round(
                (time.perf_counter() - start_time) * 1000
            ),
            "usage": response.get("usage", {}),
            "aws_request_id": response.get(
                "ResponseMetadata", {}
            ).get("RequestId")
        })

        write_audit_log(event)

        return {
            "status": status,
            "message": output
        }

    except (ClientError, BotoCoreError) as error:

        event["status"] = "ERROR"
        event["error_type"] = type(error).__name__

        if isinstance(error, ClientError):
            event["error_code"] = error.response[
                "Error"
            ]["Code"]

        write_audit_log(event)

        return {
            "status": "ERROR",
            "message": "Service unavailable. Request rejected."
        }


if __name__ == "__main__":

    print("AWS AI Security Lab - Protected Application")
    print("Amazon Bedrock Guardrails: ENABLED")
    print("Type exit to close the application.\n")

    while True:

        prompt = input("User: ")

        if prompt.lower() == "exit":
            break

        result = secure_inference(prompt)

        print("Security status:", result["status"])
        print("AI:", result["message"])
        print()

