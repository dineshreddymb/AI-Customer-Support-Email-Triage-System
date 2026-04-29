from __future__ import annotations

import re

from .schema import TriageResult, validate_triage_result


def _contains(text: str, keywords: list[str]) -> bool:
    return any(keyword in text for keyword in keywords)


def _word_count(text: str) -> int:
    return len(re.findall(r"[\w\u0600-\u06FF]+", text))


def triage_email(email_text: str) -> TriageResult:
    text = " ".join(email_text.strip().split())
    normalized = text.lower()

    if not text or _word_count(text) < 4:
        return _ambiguous_result("Email is empty or too short to identify a clear support intent.")

    is_refund = _contains(normalized, ["refund", "money back", "استرداد", "استرجاع المبلغ", "المبلغ"])
    is_return = _contains(normalized, ["return", "ارجاع", "إرجاع", "اعادة المنتج", "إعادة المنتج"])
    is_replace = _contains(normalized, ["replace", "replacement", "استبدال", "بديل"])
    is_damaged = _contains(normalized, ["damaged", "broken", "defective", "not working", "faulty", "متضرر", "مكسور", "تالف", "خربان"])
    is_delivery = _contains(normalized, ["delayed", "delay", "late", "where is my order", "not delivered", "not arrived", "delivery", "shipping", "shipment", "تأخر", "متأخر", "الشحنة", "التوصيل", "لم يصل"])
    is_wrong_item = _contains(normalized, ["wrong item", "different item", "different from what i ordered", "incorrect item", "not what i ordered", "منتج مختلف", "طلب خاطئ", "غلط"])
    is_cancel = _contains(normalized, ["cancel", "cancellation", "الغاء", "إلغاء"])
    is_general = _contains(normalized, ["size", "available", "availability", "question", "inquiry", "help", "مقاس", "متوفر", "استفسار", "مساعدة"])

    intent: str | None
    category: str | None
    confidence = 0.82
    reasoning_parts: list[str] = []

    if is_wrong_item:
        intent, category = "wrong_item_received", "order_issue"
        reasoning_parts.append("Customer reports receiving an incorrect item")
    elif is_delivery:
        intent, category = "delivery_issue", "delivery_issue"
        reasoning_parts.append("Customer asks about a delayed or missing delivery")
    elif is_damaged and is_replace:
        intent, category = "replacement_request", "product_issue"
        confidence = 0.92
        reasoning_parts.append("Customer mentions a damaged product and asks for replacement")
    elif is_damaged:
        intent, category = "product_issue", "product_issue"
        reasoning_parts.append("Customer reports a damaged or defective product")
    elif is_refund:
        intent, category = "refund_request", "refund_return"
        reasoning_parts.append("Customer asks for a refund")
    elif is_return:
        intent, category = "return_request", "refund_return"
        reasoning_parts.append("Customer asks to return a product")
    elif is_replace:
        intent, category = "replacement_request", "product_issue"
        reasoning_parts.append("Customer asks for a replacement")
    elif is_cancel:
        intent, category = "cancel_order", "order_issue"
        reasoning_parts.append("Customer asks to cancel an order")
    elif is_general and _word_count(text) >= 7:
        intent, category = "general_inquiry", "general_inquiry"
        confidence = 0.65
        reasoning_parts.append("Customer asks a general product or order question")
    else:
        return _ambiguous_result("Message does not contain enough detail to identify a specific intent.")

    urgency = _detect_urgency(normalized, is_damaged=is_damaged, is_delivery=is_delivery)
    if urgency == "high":
        confidence = min(confidence + 0.04, 0.96)

    result = {
        "intent": intent,
        "category": category,
        "urgency": urgency,
        "confidence": confidence,
        "reasoning": "; ".join(reasoning_parts) + f"; urgency appears {urgency}.",
        "suggested_reply_en": _reply_en(intent, urgency),
        "suggested_reply_ar": _reply_ar(intent, urgency),
    }
    return validate_triage_result(result)


def _detect_urgency(normalized: str, *, is_damaged: bool, is_delivery: bool) -> str:
    high_terms = ["urgent", "immediately", "asap", "today", "baby needs", "5 days", "five days", "ضروري", "عاجل", "فورا", "فورًا"]
    low_terms = ["question", "inquiry", "available", "متوفر", "استفسار"]

    if _contains(normalized, high_terms):
        return "high"
    if is_delivery and re.search(r"\b([5-9]|1[0-9])\s+days?\b", normalized):
        return "high"
    if is_damaged:
        return "medium"
    if _contains(normalized, low_terms):
        return "low"
    return "medium"


def _ambiguous_result(reasoning: str) -> TriageResult:
    return validate_triage_result(
        {
            "intent": None,
            "category": None,
            "urgency": "low",
            "confidence": 0.3,
            "reasoning": reasoning,
            "suggested_reply_en": "Thank you for contacting Mumzworld. Please share more details about your request and your order number so we can assist you.",
            "suggested_reply_ar": "شكرًا لتواصلكم مع ممزورلد. يرجى تزويدنا بتفاصيل أكثر عن طلبكم ورقم الطلب حتى نتمكن من مساعدتكم.",
        }
    )


def _reply_en(intent: str | None, urgency: str | None) -> str:
    prefix = "We are sorry for the inconvenience. " if urgency in {"high", "medium"} else "Thank you for contacting Mumzworld. "
    replies = {
        "refund_request": "Please share your order number and the reason for the refund request so we can review it and guide you through the next step.",
        "return_request": "Please share your order number and product details so we can check return eligibility and guide you through the return process.",
        "replacement_request": "Please share your order number and photos of the item so we can arrange the appropriate replacement support.",
        "delivery_issue": "Please share your order number so we can check the shipment status and update you as soon as possible.",
        "wrong_item_received": "Please share your order number and photos of the item received so we can verify the issue and arrange the next step.",
        "product_issue": "Please share your order number, product details, and photos or a short video of the issue so we can assist you quickly.",
        "cancel_order": "Please share your order number so we can check whether cancellation is still possible.",
        "general_inquiry": "Please share the product or order details and we will be happy to help.",
    }
    return prefix + replies.get(intent, "Please share more details so we can assist you.")


def _reply_ar(intent: str | None, urgency: str | None) -> str:
    prefix = "نعتذر عن الإزعاج. " if urgency in {"high", "medium"} else "شكرًا لتواصلكم مع ممزورلد. "
    replies = {
        "refund_request": "يرجى تزويدنا برقم الطلب وسبب طلب الاسترداد حتى نتمكن من مراجعته وإرشادكم للخطوة التالية.",
        "return_request": "يرجى تزويدنا برقم الطلب وتفاصيل المنتج حتى نتحقق من إمكانية الإرجاع ونوضح لكم الخطوات.",
        "replacement_request": "يرجى تزويدنا برقم الطلب وصور للمنتج حتى نتمكن من ترتيب دعم الاستبدال المناسب.",
        "delivery_issue": "يرجى تزويدنا برقم الطلب حتى نتحقق من حالة الشحنة ونوافيكم بالتحديث في أقرب وقت.",
        "wrong_item_received": "يرجى تزويدنا برقم الطلب وصور المنتج المستلم حتى نتحقق من المشكلة ونرتب الخطوة التالية.",
        "product_issue": "يرجى تزويدنا برقم الطلب وتفاصيل المنتج وصور أو فيديو قصير يوضح المشكلة حتى نتمكن من مساعدتكم بسرعة.",
        "cancel_order": "يرجى تزويدنا برقم الطلب حتى نتحقق مما إذا كان بالإمكان إلغاؤه.",
        "general_inquiry": "يرجى تزويدنا بتفاصيل المنتج أو الطلب وسيسعدنا مساعدتكم.",
    }
    return prefix + replies.get(intent, "يرجى تزويدنا بتفاصيل أكثر حتى نتمكن من مساعدتكم.")
