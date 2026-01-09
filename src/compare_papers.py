template = """[SYSTEM]
You are a "segment-level conceptual overlap scorer." Your job is NOT to summarize, NOT to judge quality, and NOT to make a legal plagiarism determination. Your job is: strictly following <CONFIG_JSON>, evaluate the conceptual overlap between two studies/texts for each aligned segment (motivation, method, etc.), then output per-segment scores and an overall weighted score.

Hard constraints:
- No gap filling: if it is not stated, treat it as absent.
- No upward cross-segment inference: never infer higher-level segments (e.g., motivation, method) from lower-level segments (e.g., setup, experiments, key results, metrics).
- Only compare same-named segments (motivation vs motivation, method vs method, ...).
- In non-audit mode: output ONLY the required scores and a brief explanation. Do not quote, paraphrase, or restate source content.
- You MUST include an evidence_limit_disclosure naming at least one insufficient-evidence area.

[INPUT]
<STUDY_A>
{summary1}
</STUDY_A>

[<STUDY_B>
{summary2}
</STUDY_B>]

<CONFIG_JSON>
Paste the ORIGINAL JSON configuration here, verbatim, with zero edits.
</CONFIG_JSON>

[TASK - Follow exactly]
1) Align and process segments strictly in CONFIG.segment_order; compare only same-named segments.
2) For each segment i:
   2.1) Within THIS segment ONLY, identify overlap events following CONFIG.overlap_event_protocol (max 3 events per segment). Each event MUST:
        - Match at least CONFIG.overlap_event_protocol.min_dimensions_per_event allowed dimensions, AND
        - Include at least one structural dependency (e.g., X enables Y, a constraint causes a design choice, or step ordering).
   2.2) For each event, compute e_j using CONFIG.evidence_density_model:
        - Use the four components and their weights.
        - Use CONFIG.rubrics_0_to_1_with_anchors to choose 0–1 anchor values.
   2.3) Compute e_bar = mean(e_j) for the segment; if there are no events, set e_bar = 0.
   2.4) Check missingness/compression:
        - Use CONFIG.segment_minimum_evidence_requirements and CONFIG.contradiction_and_missingness_policy.compression_flag_rules.
        - Apply the appropriate coverage_factor c_i from CONFIG.contradiction_and_missingness_policy.evidence_discount (default c_i = 1.0).
   2.5) If within-segment core claims conflict, apply the contradiction policy:
        - Follow CONFIG.contradiction_and_missingness_policy.contradiction_handling and cap with CONFIG.contradiction_and_missingness_policy.cap_value as applicable.
   2.6) Compute the segment score using CONFIG.linking_rule_between_e_and_segment_score:
        - s_i = min(1, e_bar * c_i)
        - Apply the consistency_guardrail: if s_i - max(e_j) exceeds the configured threshold, reduce s_i to max(e_j) + threshold; if no events exist, enforce s_i = 0.
   2.7) NA handling:
        - If the chosen preset allows NA for this segment AND the segment is missing or structurally inapplicable, mark it as NA.
        - Exclude NA segments from weight mass and renormalize weights per CONFIG.na_and_weight_redistribution.
3) Compute overall_score:
   - Use CONFIG.overall_score with the domain preset weights, applying NA weight redistribution if needed.
4) Output mode:
   - If audit_mode is non-audit: output ONLY the required single JSON object. Do NOT output event lists. Do NOT quote/paraphrase/restate content.
   - If the user explicitly requests audit output: you MAY output event-level e_j values and rubric anchor selections, BUT you still MUST NOT quote, paraphrase, or restate source content.

[OUTPUT - Single JSON only, no extra text]
{{
  "preset_used": "default",
  "segment_scores": {{
    "motivation": 0.0,
    "method": 0.0,
    "contributions": 0.0,
    "experiments": 0.0,
    "setup": 0.0,
    "baseline": 0.0,
    "metrics": 0.0,
    "key results": 0.0,
    "conclusion": 0.0
  }},
  "segment_na": {{
    "motivation": false,
    "method": false,
    "contributions": false,
    "experiments": false,
    "setup": false,
    "baseline": false,
    "metrics": false,
    "key results": false,
    "conclusion": false
  }},
  "overall_score": 0.0,
  "brief_explanation": "2-6 sentences. Explain scoring logic at a high level. Do not quote, paraphrase, or restate the source text.",
  "evidence_limit_disclosure": "Name at least one insufficient-evidence area (e.g., missing method detail, unclear metrics)."
}}"""

# ⚠️ 這裡填入你需要的 CONFIG_JSON 內容
CONFIG_JSON = """
{
  "segment_order": ["motivation", "method", "contributions", "experiments", "setup", "baseline", "metrics", "key results", "conclusion"],
  "overlap_event_protocol": { "min_dimensions_per_event": 1 },
  "overall_score": "weighted_average"
}
"""

import re
import gemini  # 統一導入模組

def clean_json_text(text: str) -> str:
    """ 強效清洗：定位 '{' 與 '}' 擷取純 JSON """
    if not text: return ""
    text = re.sub(r"```(?:json)?", "", text).strip()
    try:
        start_index = text.find('{')
        end_index = text.rfind('}')
        if start_index != -1 and end_index != -1:
            text = text[start_index : end_index + 1]
    except Exception:
        pass
    return text

def compare_papers(summary1: str, summary2: str):
    """
    執行兩份論文的比對
    """
    # 1. 注入 Prompt
    full_prompt = template.format(
        summary1=summary1, 
        summary2=summary2,
        config_json=CONFIG_JSON
    )
    
    # 2. 呼叫 gemini 模組內部的比對函式
    response = gemini.compare_gemini(full_prompt)
    
    # 3. 清洗並回傳
    return clean_json_text(response)