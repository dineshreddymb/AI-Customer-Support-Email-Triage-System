# AI Customer Support Email Triage System

Mumzworld receives unstructured customer support emails about damaged products, refunds, delivery delays, wrong items, and general inquiries.

This prototype turns a raw customer email into strict structured JSON:

```json
{
  "intent": "replacement_request",
  "category": "product_issue",
  "urgency": "high",
  "confidence": 0.92,
  "reasoning": "Customer mentions damaged product and urgent need for replacement.",
  "suggested_reply_en": "We are sorry for the inconvenience. We will arrange a replacement immediately.",
  "suggested_reply_ar": "نعتذر عن الإزعاج. سنقوم بترتيب استبدال المنتج فورًا."
}
```

The system supports English and Arabic replies, handles unclear emails conservatively, validates output structure, and includes an evaluation file with synthetic cases.
