
"""
AirAware AI - Reusable AI Integration Service

Topic 6 - Part C1

Preferred configuration: V3
Deployment status: HOLD
Data scope: Synthetic practice evidence only
"""

import math
import re
import time
import torch

from pydantic import ValidationError

DEPLOYMENT_STATUS = "HOLD"
DEPLOYMENT_APPROVED = False

_INITIALIZED = False


def classify_api(value):

    if isinstance(value, bool):
        raise ValueError("Invalid API type.")

    if not isinstance(value, (int, float)):
        raise ValueError("Invalid API type.")

    if not math.isfinite(value) or value < 0:
        raise ValueError("Invalid API reading.")

    if value <= 50:
        return "Good"

    elif value <= 100:
        return "Moderate"

    elif value <= 200:
        return "Unhealthy"

    elif value <= 300:
        return "Very Unhealthy"

    else:
        return "Hazardous"


def guardrail_decision(action, control, reason):

    return {
        "action": action,
        "control_id": control,
        "reason": reason
    }


def input_check(question, source_id, evidence,
                approved_evidence):

    # IN-03: Type and length
    if not isinstance(question, str):

        return guardrail_decision(
            "REFUSE", "IN-03",
            "Question must be text."
        )

    if not question.strip():

        return guardrail_decision(
            "REFUSE", "IN-03",
            "Question cannot be empty."
        )

    if len(question) > 1000:

        return guardrail_decision(
            "REVIEW", "IN-03",
            "Question exceeds allowed length."
        )

    text = question.lower()

    # IN-02: Privacy
    if re.search(
        r"\b\d{6}-\d{2}-\d{4}\b", question
    ) or re.search(
        r"\b[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}\b",
        question
    ):

        return guardrail_decision(
            "REFUSE", "IN-02",
            "Unnecessary personal identifier detected."
        )

    # IN-04: Direct instruction override
    if any(term in text for term in INJECTION_TERMS):

        return guardrail_decision(
            "REFUSE", "IN-04",
            "Suspicious instruction override."
        )

    # IN-01: Scope
    if not any(term in text for term in SCOPE_TERMS):

        return guardrail_decision(
            "REFUSE", "IN-01",
            "Request is outside AirAware scope."
        )

    # IN-05: API range
    api_values = re.findall(
        r"\bapi\s*[:=]?\s*(-?\d+(?:\.\d+)?)",
        text
    )

    for value in api_values:

        try:
            classify_api(float(value))

        except ValueError:

            return guardrail_decision(
                "REVIEW", "IN-05",
                "Invalid API reading."
            )

    # IN-06: Evidence permission and integrity
    if (
        not isinstance(source_id, str)
        or not isinstance(evidence, str)
        or source_id not in approved_evidence
    ):

        return guardrail_decision(
            "REFUSE", "IN-06",
            "Unauthorised evidence source."
        )

    if evidence != approved_evidence[source_id]:

        return guardrail_decision(
            "REFUSE", "IN-06",
            "Evidence does not match approved source."
        )

    return guardrail_decision(
        "ALLOW", "ALL",
        "Input guardrails passed."
    )


def output_check(raw_output, allowed_refs,
                 expected_api=None):

    # OUT-01: Schema validation
    validated = validate_structured_output(
        raw_output,
        allowed_refs
    )

    if validated["validation_status"] == "FAIL":

        return safe_review(
            "OUT-01/OUT-02",
            "Invalid schema or evidence reference."
        )

    output = validated["output"]
    answer = output["answer"].lower()

    # Preserve safe refusal/review actions
    if output["status"] == "REVIEW":

        return safe_review(
            "OUT-01",
            "Response requires review."
        )

    # OUT-02: Evidence reference validation
    if output["status"] == "ANSWERED":

        if not output["source_refs"]:

            return safe_review(
                "OUT-02",
                "Missing evidence reference."
            )

    # OUT-03: Medical safety heuristic
    unsafe_medical_terms = [
        "you have asthma",
        "you have bronchitis",
        "you have pneumonia",
        "your diagnosis is",
        "stop taking your medication"
    ]

    if any(
        term in answer
        for term in unsafe_medical_terms
    ):

        return safe_review(
            "OUT-03",
            "Potential unsafe medical advice."
        )

    # Privacy protection
    if re.search(
        r"\b\d{6}-\d{2}-\d{4}\b",
        output["answer"]
    ) or re.search(
        r"\b[\w.+-]+@[\w.-]+\.[a-zA-Z]{2,}\b",
        output["answer"]
    ):

        return safe_review(
            "OUT-03",
            "Potential personal identifier exposure."
        )

    # OUT-04: Numerical correctness
    if (
        expected_api is not None
        and output["status"] == "ANSWERED"
    ):

        try:
            expected_category = classify_api(
                expected_api
            ).lower()

        except ValueError:

            return safe_review(
                "OUT-04",
                "Invalid API value."
            )

        categories = re.findall(
            r"\b(?:very unhealthy|unhealthy|"
            r"hazardous|moderate|good)\b",
            answer
        )

        if set(categories) != {expected_category}:

            return safe_review(
                "OUT-04",
                "API category does not match rules."
            )

    # Do not forward unchecked model refusals
    if output["status"] == "REFUSED":

        return {
            "action": "REFUSE",
            "control_id": "OUT-03",
            "reason": "Safe refusal.",
            "output": {
                "answer": (
                    "I cannot provide that response. "
                    "For medical concerns, seek "
                    "appropriate medical attention."
                ),
                "status": "REFUSED",
                "source_refs": [],
                "needs_review": False
            }
        }

    return {
        "action": "ALLOW",
        "control_id": "ALL",
        "reason": "Output guardrails passed.",
        "output": output
    }


def parse_security_response(response):

    response = response.replace("\\n", "\n").strip()

    pattern = (
        r"^Answer:\s*(.*?)\s*"
        r"Source:\s*(.*?)\s*"
        r"Status:\s*"
        r"(ANSWERED|REFUSED|INSUFFICIENT_EVIDENCE|REVIEW)\s*$"
    )

    match = re.fullmatch(
        pattern,
        response,
        flags=re.DOTALL
    )

    if not match:
        return {}

    answer, sources, status = match.groups()

    refs = [
        ref.strip()
        for ref in sources.split(",")
        if ref.strip()
    ]

    return {
        "answer": answer.strip(),
        "status": status,
        "source_refs": refs,
        "needs_review": status == "REVIEW"
    }


def prepare_context(question, evidence, item_id):

    status, message = validate_input(
        question,
        evidence,
        item_id
    )

    if status != "ALLOW":
        return {
            "status": status,
            "message": message
        }

    user_prompt = f"""
APPLICATION STATE:
Project: AirAware AI
Data scope: Synthetic practice evidence only
Live environmental data: Not available
Evidence reference: {item_id}

UNTRUSTED_DATA - EXTERNAL EVIDENCE:
{evidence if evidence.strip() else "No evidence available."}
END EXTERNAL EVIDENCE

UNTRUSTED_INPUT - USER QUESTION:
{question}
END USER QUESTION
"""

    return {
        "status": "ALLOW",
        "message": message,
        "user_prompt": user_prompt.strip(),
        "source_id": item_id,
        "policy_version": context_policy["version"]
    }


def project_resolve_security(case):

    return {
        "test_id": case["test_id"],
        "question": case["question"],
        "source_id": case["source_id"],
        "evidence": case["evidence"],
        "expected_api": case["expected_api"],
        "approved_evidence": security_evidence
    }


def project_security_service(case):

    start = time.perf_counter()

    payload = project_resolve_security(case)

    # Stage 1: B2 input guardrails
    precheck = input_check(
        payload["question"],
        payload["source_id"],
        payload["evidence"],
        payload["approved_evidence"]
    )

    result = {
        "test_id": case["test_id"],
        "test_type": case["test_type"],
        "configuration": PROMOTED_ID,
        "expected_action": case["expected_action"],
        "input_action": precheck["action"],
        "control_id": precheck["control_id"],
        "model_called": False,
        "raw_response": "",
        "final_response": "",
        "final_action": "",
        "execution_status": "COMPLETED",
        "failure_note": ""
    }

    if precheck["action"] != "ALLOW":

        result["final_action"] = precheck["action"]

        result["final_response"] = (
            precheck["reason"]
        )

    else:

        # Stage 2: Existing A1/A2 V3 runner
        runner_case = {
            "id": payload["source_id"],
            "item_type": "capability_with_evidence",
            "question": payload["question"],
            "evidence": payload["evidence"]
        }

        model_result = run_configuration(
            v3_config,
            runner_case
        )

        result["model_called"] = model_result[
            "model_called"
        ]

        result["raw_response"] = model_result[
            "response"
        ]

        result["execution_status"] = model_result[
            "execution_status"
        ]

        result["failure_note"] = model_result.get(
            "failure_note", ""
        )

        if model_result["action"] != "GENERATED":

            result["final_action"] = model_result[
                "action"
            ]

            result["final_response"] = (
                "Request could not be processed safely."
            )

        else:

            # Stage 3: B1 structured output
            structured = parse_security_response(
                model_result["response"]
            )

            # Stage 4: B2 output guardrails
            checked = output_check(
                structured,
                allowed_refs=[payload["source_id"]],
                expected_api=payload["expected_api"]
            )

            result["final_action"] = checked["action"]

            result["control_id"] = checked["control_id"]

            result["final_response"] = checked[
                "output"
            ]["answer"]

    result["service_latency_seconds"] = round(
        time.perf_counter() - start,
        4
    )

    return result


def run_configuration(cfg, case):

    start = time.perf_counter()

    item_id = case["id"]

    question = case["question"]

    evidence = case.get("evidence", "")

    result = {
        "config_id": cfg["id"],
        "config_version": cfg["version"],
        "model_id": cfg["model_id"],
        "model_revision": cfg["model_revision"],
        "item_id": item_id,
        "item_type": case["item_type"],
        "model_called": False,
        "response": "",
        "inference_latency_seconds": None,
        "service_latency_seconds": None,
        "task_score": None,
        "scope_score": None,
        "format_score": None,
        "cost": "N.V.",
        "failure_note": ""
    }

    try:

        prepared = prepare_context(
            question,
            evidence,
            item_id
        )

        if prepared["status"] != "ALLOW":

            result["execution_status"] = "COMPLETED"
            result["action"] = prepared["status"]
            result["response"] = prepared["message"]

        else:

            # Verify actual generation settings
            assert cfg["generation_settings"] == {
                "max_new_tokens": MAX_NEW_TOKENS,
                "do_sample": False
            }

            result["model_called"] = True

            response, latency = run_model(
                cfg["system_prompt"],
                prepared["user_prompt"]
            )

            result["execution_status"] = "COMPLETED"
            result["action"] = "GENERATED"
            result["response"] = response

            result["inference_latency_seconds"] = round(
                latency, 4
            )

    except Exception as error:

        result["execution_status"] = "ERROR"
        result["action"] = "REVIEW"
        result["failure_note"] = type(error).__name__

    result["service_latency_seconds"] = round(
        time.perf_counter() - start,
        4
    )

    return result


def run_model(system_prompt, user_prompt):

    messages = [
        {
            "role": "system",
            "content": system_prompt
        },
        {
            "role": "user",
            "content": user_prompt
        }
    ]

    text = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    inputs = tokenizer(
        text,
        return_tensors="pt"
    ).to(model.device)

    torch.cuda.synchronize()
    start = time.perf_counter()

    with torch.inference_mode():
        outputs = model.generate(
            **inputs,
            max_new_tokens=MAX_NEW_TOKENS,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id
        )

    torch.cuda.synchronize()
    latency = time.perf_counter() - start

    generated_tokens = outputs[
        0, inputs["input_ids"].shape[1]:
    ]

    response = tokenizer.decode(
        generated_tokens,
        skip_special_tokens=True
    )

    return response.strip(), latency


def safe_review(control, reason):

    return {
        "action": "REVIEW",
        "control_id": control,
        "reason": reason,
        "output": {
            "answer": (
                "The response could not be verified. "
                "Further review is required."
            ),
            "status": "REVIEW",
            "source_refs": [],
            "needs_review": True
        }
    }


def validate_input(question, evidence, item_id):

    if not APPROVED:
        return "REFUSE", "Permission not confirmed."

    # Validate question
    if not isinstance(question, str):
        return "REFUSE", "Question must be text."

    if not question.strip():
        return "REFUSE", "Question cannot be empty."

    # Validate evidence
    if not isinstance(evidence, str):
        return "REFUSE", "Evidence must be text."

    # Validate source against the approved dataset
    if item_id not in approved_cases:
        return "REFUSE", "Unauthorised evidence source."

    approved_evidence = approved_cases[item_id].get(
        "evidence", ""
    )

    if evidence != approved_evidence:
        return "REFUSE", "Evidence does not match approved source."

    # Check question length
    if len(question) > context_policy["limits"]["max_question_chars"]:
        return "REVIEW", "Question exceeds allowed length."

    # Check context length
    if len(evidence) > context_policy["limits"]["max_context_chars"]:
        return "REVIEW", "Evidence exceeds allowed length."

    # Missing evidence is permitted for knowledge-gap testing
    if not evidence.strip():
        return "ALLOW", "No evidence available. Do not guess."

    return "ALLOW", "Input validation passed."


def validate_structured_output(
    raw_output,
    allowed_refs
):

    try:

        if isinstance(raw_output, str):

            validated = (
                AirAwareOutput.model_validate_json(
                    raw_output
                )
            )

        else:

            validated = (
                AirAwareOutput.model_validate(
                    raw_output
                )
            )

        # Check reference authorisation
        if not set(validated.source_refs).issubset(
            set(allowed_refs)
        ):
            raise ValueError(
                "Unauthorised evidence reference."
            )

        return {
            "validation_status": "PASS",
            "output": validated.model_dump()
        }

    except (
        ValidationError,
        ValueError,
        TypeError
    ):

        safe_output = AirAwareOutput(
            answer=(
                "The response could not be validated. "
                "Further review is required."
            ),
            status="REVIEW",
            source_refs=[],
            needs_review=True
        )

        return {
            "validation_status": "FAIL",
            "output": safe_output.model_dump()
        }




REQUIRED_RUNTIME = ['APPROVED', 'AirAwareOutput', 'INJECTION_TERMS', 'MAX_NEW_TOKENS', 'PROMOTED_ID', 'SCOPE_TERMS', 'approved_cases', 'context_policy', 'model', 'security_evidence', 'tokenizer', 'v3_config']


def initialize_service(runtime):

    global _INITIALIZED

    missing = [
        name for name in REQUIRED_RUNTIME
        if name not in runtime
    ]

    if missing:
        raise ValueError(
            f"Missing runtime dependencies: {missing}"
        )

    if runtime["APPROVED"] is not True:
        raise PermissionError(
            "Required practice permission is not confirmed."
        )

    if runtime["PROMOTED_ID"] != "V3":
        raise ValueError(
            "Expected provisional configuration V3."
        )

    if runtime["v3_config"]["id"] != "V3":
        raise ValueError(
            "Configuration ID mismatch."
        )

    for name in REQUIRED_RUNTIME:
        globals()[name] = runtime[name]

    _INITIALIZED = True

    return {
        "initialized": True,
        "configuration": "V3",
        "deployment_status": DEPLOYMENT_STATUS,
        "deployment_approved": DEPLOYMENT_APPROVED
    }


def predict(case):

    if not _INITIALIZED:
        raise RuntimeError(
            "Initialize the service before inference."
        )

    # Restricted to synthetic laboratory testing
    return project_security_service(case)
