# Incident Report Generator — 資安事件通報報告產生器

Generate cybersecurity incident reports in the official Taiwan government format (個人資料侵害事故通報與紀錄表) as `.docx` files.

This skill is designed for [Claude Code](https://docs.anthropic.com/en/docs/claude-code) and follows the notification format required by Taiwan's Ministry of Digital Affairs (數位發展部) under the Personal Data Protection Act (個人資料保護法).

## When to Use

Use this skill when the user asks to:
- Create a cybersecurity incident report (資安事件報告)
- Generate a government notification form (通報表)
- Write an incident report for a Taiwan regulatory body
- Respond to a data breach notification requirement
- Create a 個人資料侵害事故通報 document

Trigger words: "incident report", "資安事件", "通報", "個資事件", "data breach report", "事故報告", "通報表"

## Report Format

The report follows Taiwan's official **個人資料侵害事故通報與紀錄表** format, consisting of two parts:

### Part 1: 個人資料侵害事故通報與紀錄表 (Government Form)

A structured table form with these fields:
- **事業名稱** / **通報機關**: Company name and receiving agency
- **通報時間**: Notification timestamp
- **通報人**: Reporter name, title, phone, email, address
- **事件發生時間**: When the incident occurred
- **事件發生種類**: Incident type checkboxes (竊取/洩漏/竄改/毀損/滅失/其他)
- **個資侵害之總筆數**: Number of records affected (一般個/特種個)
- **發生原因及事件摘要**: Cause and summary
- **損害狀況**: Damage assessment
- **個資侵害可能結果**: Possible consequences
- **擬採取之因應措施**: Planned countermeasures
- **擬採通知當事人之時間及方式**: Notification plan for affected individuals
- **72小時通報**: Whether reported within 72 hours

### Part 2: 附錄 — 說明文件 (Detailed Explanation)

The appendix follows this section structure:
1. **一、事件摘要** — What happened, when, scope
2. **二、與本公司之關聯** — How the company is connected to the incident
3. **三、事件時間軸** — Chronological table of events and response actions
4. **四、本公司系統安全架構說明** — Technical security overview:
   - 4.1 基礎架構 (Infrastructure)
   - 4.2 加密與金鑰管理 (Encryption & Key Management)
   - 4.3 API 安全 (API Security)
   - 4.4 監控與威脅偵測 (Monitoring & Threat Detection)
   - 4.5 入侵偵測與防禦 (IDS/IPS)
   - 4.6 存取控制 (Access Control)
5. **五、系統排查報告** — Audit results table (item, scope, result)
6. **六、結論** — Key conclusions
7. **七、後續措施** — Follow-up actions

## Document Formatting Specifications

### Page Setup
- **Page size**: A4 (21.00 cm × 29.70 cm)
- **Margins**: Top 1.45 cm, Bottom 2.45 cm, Left 1.99 cm, Right 1.95 cm

### Fonts
- **Government form (Part 1)**: 楷體 (Kai), 14pt
- **Appendix headings (Heading 2)**: Default heading font, 14pt
- **Appendix sub-headings (Heading 3)**: Default heading font, 12pt
- **Body text**: Calibri, ~11pt

### Tables
- **Government form**: 3-column table with merged cells, bordered
- **Timeline table**: 2 columns (時間, 事件)
- **Audit results table**: 4 columns (項次, 排查項目, 排查範圍, 結果)

## How to Generate

Use the Python script at the skill directory's `generate.py`.

### Steps

1. **Establish every fact from evidence**: a log query, a ticket, a decision by a named person. Keep the source and its date next to each fact, and ask the user for what you cannot establish:
   - What happened, when it happened, and when the company became aware of it (the 72 hours count from awareness)
   - How the company is involved
   - Which data was affected, how many records (general and special), and how they were counted
   - Who signs the report: name, title, phone, email
   - Receiving agency

2. **Run the generator**:
```bash
python3 generate.py --output /path/to/output.docx --config /path/to/config.json
```

Or call the `generate_report()` function directly from Python with a config dict.

3. **Config JSON structure.** Copy this sample and replace every 「（待查證…）」 and `null` with an established fact. The generator marks each fact that is still missing, lists it in red at the top of the document, and prints `NOT READY TO SEND`:
```json
{
  "company_name": "（待查證：公司名稱）",
  "receiving_agency": "數位發展部數位產業署",
  "report_date": "2026-03-09",
  "report_time": "（待查證：HH:MM）",
  "reporter": {
    "name": "（待查證：簽名的人）",
    "title": "（待查證）",
    "phone": "（待查證）",
    "email": "（待查證）",
    "address": "公司地址"
  },
  "incident_date": "（待查證：YYYY-MM-DD）",
  "incident_type": "（待查證：竊取／洩漏／竄改／毀損／滅失／其他，擇一）",
  "incident_type_note": "",
  "records_affected": "（待查證：筆數與計算方式）",
  "general_records": null,
  "special_records": null,
  "cause_summary": "請參考底部附錄",
  "damage": "（待查證）",
  "possible_consequences": "（待查證）",
  "countermeasures": "請參考底部附錄",
  "notification_plan": "（待查證：何時、用什麼方式通知當事人）",
  "within_72_hours": null,
  "within_72_hours_reason": "",
  "appendix": {
    "title": "<事件名稱> — 向主管機關通報說明文件",
    "doc_nature": "資安事件通報說明",
    "sections": {
      "summary": "（待查證）",
      "relation": "（待查證）",
      "relation_conclusion": "",
      "relation_details": [],
      "timeline": [
        [
          "（待查證：YYYY/MM/DD HH:MM）",
          "（待查證）"
        ]
      ],
      "security_architecture": {
        "intro": "（待查證）",
        "standards_intro": "",
        "standards": [],
        "subsections": {
          "4.1 基礎架構": [
            "（待查證）"
          ],
          "4.5 入侵偵測與防禦": {
            "intro": "（待查證）",
            "items": [
              "（待查證）"
            ]
          },
          "4.6 存取控制": {
            "system_title": "系統層存取控制（IAM）",
            "system_items": [
              "（待查證）"
            ],
            "app_title": "應用層存取控制（RBAC）",
            "app_items": [
              "（待查證）"
            ]
          }
        }
      },
      "audit_procedures": [
        "（待查證：這次真的照做的內部程序）"
      ],
      "audit_results": [
        [
          "WAF 日誌分析",
          "（待查證：查了什麼、哪段期間）",
          "（待查證：查到的結果）"
        ]
      ],
      "audit_conclusion": "（待查證）",
      "conclusions": [
        "（待查證）"
      ],
      "follow_up": [
        "（待查證）"
      ]
    }
  }
}
```

4. **Finish.** The report is ready for the person who signs it when the command no longer prints `NOT READY TO SEND` and every statement in sections 四 to 六 can be traced to its source and date.

## Customization

### Security Architecture

`"security_architecture": "template"` fills section 四 with a ready-made text, and `"audit_procedures": "template"` cites a ready-made list of procedures. Prove each line for your own company before you send it, and rewrite the lines that do not hold.

The `security_architecture` section in the config supports these subsection formats:

**Simple list** (for 4.1–4.4):
```json
"4.1 基礎架構": ["Point 1", "Point 2"]
```

**Intro + items** (for 4.5):
```json
"4.5 入侵偵測與防禦": {
  "intro": "Overview paragraph...",
  "items": ["Detail 1", "Detail 2"]
}
```

**Dual-section** (for 4.6):
```json
"4.6 存取控制": {
  "system_title": "System-level title",
  "system_items": ["Item 1"],
  "app_title": "App-level title",
  "app_items": ["Item 1"]
}
```

### Audit Results

The audit results table accepts rows of `[item_name, scope, result]`:
```json
"audit_results": [
  ["CloudTrail API 呼叫稽核", "2026/03/05–03/09，全部 region 的管理事件", "12 筆 AccessDenied，都來自已停用的部署帳號"],
  ["Security Hub 安全態勢檢查", "未執行", "事件期間還沒啟用這項服務"]
]
```

## Common Audit Items for AWS-based Systems

Run each check for the period of the incident and write down what was searched, the period, and what was found. A check that could not be run stays in the table as 「未執行」 with the reason. Typical checks:

1. GuardDuty 威脅偵測紀錄 — System threat detection
2. GuardDuty IAM 異常連線偵測 — IAM credential anomaly detection
3. Security Hub 安全態勢檢查 — Unified security posture
4. CloudTrail API 呼叫稽核 — Full API access audit
5. WAF 日誌分析 — Web Application Firewall logs
6. Database 資料存取紀錄 — Database read/write operations
7. Lambda/Function 執行日誌 — Compute function execution logs
8. Secrets Manager 存取紀錄 — Secret access audit
9. KMS 金鑰使用紀錄 — Encryption key usage audit

## Common Internal Procedure References

Reference the procedures that were followed. Typical ones:

- Network Security Management (網路安全管理程序)
- Access Control Management (存取控制管理程序)
- Information Security Incident Management (資訊安全事件管理程序)
- Personal Data Management (個人資料管理程序)
- Incident Notification & Crisis Management (資訊安全事件通報及危機處理作業說明書)
- Account & Password Management (帳號及密碼管理要點)
- Firewall Management (防火牆管理作業說明書)
- Encryption Key Management (加密金鑰管理作業說明書)

## Compliance Standards

Reference a standard only while the company holds the valid certificate:
- **PCI DSS** (Payment Card Industry Data Security Standard) — for payment processing
- **ISO 27001** (ISMS) — Information Security Management System
- **ISO 27701** (PIMS) — Privacy Information Management System
- **Taiwan PDPA** (個人資料保護法) — Personal Data Protection Act
