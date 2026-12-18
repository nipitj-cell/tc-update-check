# tc-sync-watch

repo นี้คือ skill `eng-spec-change-watch` (ชื่อ repo เปลี่ยนเป็น `tc-sync-watch` ชื่อ skill และคำสั่ง `/eng-spec-change-watch` ไม่เปลี่ยน)

Agent skill สำหรับ QA: **กวาด ticket ที่เขียน test case ไปแล้ว แล้วบอกว่า spec (AC / EC / business rules) เปลี่ยนหรือเปล่า** หลังจากที่เราเขียน TC

เช็คจากประวัติการแก้ไข (changelog) ของ ticket แล้วรายงานว่า *อะไรเปลี่ยนสุทธิ*, *ใครแก้*, *มีคอมเมนต์ใหม่ไหม* เพื่อให้คนตัดสินใจว่าจะอัปเดต TC ตัวไหน — skill นี้ **อ่านอย่างเดียว** ไม่แก้ TC / ticket / ชีท และไม่โพสต์ข้อความเอง

---

## สารบัญ

1. [skill นี้แก้ปัญหาอะไร](#1-skill-นี้แก้ปัญหาอะไร)
2. [สิ่งที่ต้องมีก่อนใช้](#2-สิ่งที่ต้องมีก่อนใช้)
3. [ติดตั้ง](#3-ติดตั้ง)
4. [ตั้งค่าให้ตรงกับ project (ทำครั้งเดียว)](#4-ตั้งค่าให้ตรงกับ-project-ทำครั้งเดียว)
5. [วิธีใช้ทีละขั้น](#5-วิธีใช้ทีละขั้น)
6. [ลองสคริปต์ด้วยตัวอย่าง (ไม่ต้องต่อ ticket จริง)](#6-ลองสคริปต์ด้วยตัวอย่าง-ไม่ต้องต่อ-ticket-จริง)
7. [สคริปต์คิดความต่างยังไง](#7-สคริปต์คิดความต่างยังไง)
8. [รันเทสต์](#8-รันเทสต์)
9. [ข้อจำกัดที่ควรรู้](#9-ข้อจำกัดที่ควรรู้)
10. [โครงสร้างไฟล์](#10-โครงสร้างไฟล์)

---

## 1. skill นี้แก้ปัญหาอะไร

เขียน TC เสร็จแล้ว ต่อมา PO หรือ dev มาแก้ AC / EC ใน ticket โดยไม่มีใครบอก QA → TC ล้าสมัยโดยไม่รู้ตัว

แทนที่จะไล่เปิด ticket ทีละใบ skill นี้จะ:

- หา ticket ที่มี TC แล้วและ **ถูกอัปเดตตั้งแต่เวลาที่กำหนด**
- คิด **ความต่างสุทธิ** ของ AC / EC / business rules — แก้แล้วแก้กลับ หรือแก้แค่ช่องว่าง/การจัดรูปแบบ **ไม่นับ**
- สรุปเป็นตารางให้คุณเลือกว่าจะอัปเดต TC ใบไหน แล้วส่งต่อให้ skill เขียน TC ของ project

## 2. สิ่งที่ต้องมีก่อนใช้

| ต้องมี | ใช้ทำอะไร |
|---|---|
| AI agent ที่อ่าน `SKILL.md` ได้ (ทดสอบแนวทางกับ Claude Code) | รันขั้นตอนของ skill |
| `python3` (ไม่ต้องลง package เพิ่ม) | รัน `scripts/spec_diff.py` |
| ทางให้ agent ดึง ticket พร้อม **changelog และคอมเมนต์** จาก issue tracker ของคุณ (เช่น connector / API) | ขั้นที่ 3 ของ skill ตัวสคริปต์รับรูปแบบ JSON ของ Jira (ดู [ข้อจำกัด](#9-ข้อจำกัดที่ควรรู้)) |
| ตารางติดตาม TC ของ project (ชีทหรือไฟล์ที่ระบุว่า ticket ไหนมี TC แล้ว) | ขั้นที่ 1 ใช้เลือก ticket ที่จะกวาด |

## 3. ติดตั้ง

```bash
git clone https://github.com/nipitj-cell/tc-sync-watch.git
ln -s "$PWD/tc-sync-watch" ~/.claude/skills/eng-spec-change-watch
```

เปิด session ใหม่ของ Claude Code แล้วพิมพ์ `/eng-spec-change-watch` เพื่อเรียกใช้

> ใช้ agent ตัวอื่น: skill นี้เขียนเป็นภาษากลาง ไม่ผูกกับเครื่องมือ — ให้ agent อ่าน `SKILL.md` ตามวิธีโหลด skill ของ agent นั้น

## 4. ตั้งค่าให้ตรงกับ project (ทำครั้งเดียว)

เปิด `SKILL.md` แล้วแทนค่าที่เป็น placeholder:

| ที่ไหน | ค่าที่ต้องใส่ |
|---|---|
| Step 1 `TODO: กำหนดตาม project` | ที่อยู่ของตารางติดตาม TC และคอลัมน์ ticket / ลิงก์ TC / ช่องทางรีวิวเดิม |
| Step 1 `<po-account-id>` | account id ของ PO ใน issue tracker (ใช้ติดป้าย `(PO)` ให้ผู้แก้) — ถ้าไม่ใส่ จะแสดงเป็นชื่อเฉยๆ ไม่เดาบทบาท |
| Step 1 `--section "<หัวข้อ>=<ชื่อ>"` | ชื่อ section เพิ่มเติมใน ticket template ที่อยากติดตาม เช่น `--section "out of scope=OUT"` |
| Step 2 `TODO: กำหนดตาม project` | ถ้าทีมนับสถานะอื่นนอกจากกลุ่ม Done เป็น "ปิดงานแล้ว" ให้แก้เงื่อนไข JQL `statusCategory != Done` |
| Step 4 `TODO: กำหนดที่เก็บตาม project` | ที่เก็บเวลาตรวจล่าสุดของแต่ละ ticket (ไฟล์ ชีท หรืออื่นๆ) |
| Next | skill เขียน/อัปเดต TC ที่ทีมคุณใช้ |

## 5. วิธีใช้ทีละขั้น

เรียกใช้:

```
/eng-spec-change-watch 7d            # ย้อนหลัง 7 วัน
/eng-spec-change-watch 2026-12-15    # ตั้งแต่วันที่ระบุ
/eng-spec-change-watch               # นับจากรอบตรวจล่าสุดของแต่ละ ticket
```

skill จะทำตามลำดับนี้:

| ขั้น | ทำอะไร | คุณต้องทำอะไร |
|---|---|---|
| 1 | อ่านตารางติดตามเลือกเฉพาะ ticket ที่มี TC แล้ว และกำหนดช่วงเวลา | ถ้ายังไม่เคยตรวจและไม่ได้ระบุช่วงเวลา skill จะ **ถามคุณหนึ่งครั้ง** (เสนอ 7 วัน) — ไม่เดาวันที่ |
| 2 | ค้น ticket ที่ `updated` ตั้งแต่ช่วงเวลานั้น **และยังไม่ Done** (ticket ที่ Done แล้วไม่หยิบมาทำ แจ้งแค่จำนวนที่ข้าม) | — |
| 3 | ดึง changelog + คอมเมนต์ของ ticket ที่ถูกอัปเดต แล้วรัน `spec_diff.py` คิดความต่างสุทธิ | — |
| 4 | รายงานเป็นตาราง แล้ว **หยุดรอคุณ** | เลือกว่าจะอัปเดต TC ของ ticket ไหน |
| 5 | ส่ง ticket ที่เลือกต่อให้ skill เขียน TC ทีละใบ | อนุมัติ draft ตามขั้นตอนของ skill นั้น |

ตัวอย่างรายงานที่ได้ (ขั้น 4):

| Ticket | AC/EC/BR เปลี่ยนสุทธิ | ใครแก้ | คอมเมนต์ใหม่ | อื่นๆ |
|---|---|---|---|---|
| KEY-1 | AC_02 แก้ · EC_02 เพิ่ม | Dev One | 1 (QA One) | สถานะเปลี่ยน |
| KEY-2 | — (ไม่กระทบ AC/EC: section อื่นเปลี่ยน) | Dev Two | 0 | — |

กฎสำคัญที่ skill ยึด: ticket ที่ Done แล้วไม่ถูกหยิบมาทำ, จะเรียกว่า "AC/EC เปลี่ยน" ได้ก็ต่อเมื่อสคริปต์ให้ `changes` ของ ticket นั้น, ไม่เดาช่วงเวลา, ไม่เดาบทบาทของผู้แก้, และไม่เขียนอะไรลง ticket / TC / ช่องทางแชทเอง

## 6. ลองสคริปต์ด้วยตัวอย่าง (ไม่ต้องต่อ ticket จริง)

มีไฟล์ตัวอย่างสังเคราะห์ใน `examples/issue.sample.json` (ไม่ใช่ข้อมูลจริง) — ticket ที่ถูกแก้ description 2 ครั้ง และมีคอมเมนต์ 1 อัน

```bash
python3 -I scripts/spec_diff.py scan \
  --file examples/issue.sample.json \
  --since 2026-12-05T00:00:00+07:00
```

ผลที่ได้:

```json
{
  "description_edits": 1,
  "editors": [
    [
      "Dev One",
      "acc-dev"
    ]
  ],
  "changes": [
    {
      "id": "AC_02",
      "kind": "modified",
      "old": "Given empty form, When submit | Then see error",
      "new": "Given empty form, When submit | Then see inline error under each field"
    },
    {
      "id": "EC_02",
      "kind": "added",
      "new": "Given slow network, When submit | Then see spinner"
    }
  ],
  "last_edit": "2026-12-10T10:00:00.000+0700",
  "comments": [
    {
      "created": "2026-12-11T09:00:00.000+0700",
      "author": "QA One",
      "accountId": "acc-qa"
    }
  ]
}
```

อ่านผล:

- `changes` — รายการที่เปลี่ยนสุทธิ: `added` เพิ่มใหม่ · `removed` ถูกลบ · `modified` ถูกแก้ (มี `old` / `new`) · `block_changed` สำหรับ business rules / precondition / section เพิ่มเติม (มีบรรทัดที่เพิ่ม/ลบ)
- `editors` — ผู้ที่แก้ description ในช่วงนั้น · `comments` — คอมเมนต์ใหม่ในช่วงนั้น (ชื่อ/เวลา ไม่มีเนื้อหา)
- ลองเปลี่ยน `--since` เป็น `2026-12-20T00:00:00+07:00` (หลังการแก้ทั้งหมด) จะได้ `description_edits: 0`, `changes: []`

## 7. สคริปต์คิดความต่างยังไง

1. เอาเฉพาะการแก้ฟิลด์ `description` ที่เกิด **หลัง** เวลา `--since`
2. เอาข้อความ description **ก่อนการแก้ครั้งแรกในช่วง** เทียบกับ **ข้อความล่าสุด** — แก้ 25 ครั้งที่หักล้างกันเองจึงได้ผล "ไม่เปลี่ยน"
3. ตัดความต่างที่ไม่ใช่เนื้อหา: ช่องว่างซ้ำ, non-breaking space, อักขระล่องหน
4. แยกส่วนจากหัวข้อ `Business Rules` · `Acceptance Criteria` · `Exceptional Case` · `Precondition` (และหัวข้อที่เพิ่มด้วย `--section`) แถวตารางที่ขึ้นต้นด้วยรหัส `AC_nn` / `EC_nn` เทียบเป็นรายแถว ส่วนอื่นเทียบเป็นรายบรรทัด

## 8. รันเทสต์

```bash
python3 -I -m unittest discover -s scripts/tests
```

ครอบคลุม: แยก AC/EC ทั้งรูปแบบ markdown และ wiki, ไม่เปลี่ยน = 0 รายการ, เปลี่ยนแค่ช่องว่าง = 0, แก้/เพิ่ม/ลบ, แก้แล้วแก้กลับ, การตัดช่วงเวลา และการนับคอมเมนต์

## 9. ข้อจำกัดที่ควรรู้

- **ทดสอบกับรูปแบบข้อมูลของ Jira เท่านั้น** (`changelog.histories[].items[]` ที่ `field = description` และ `fields.comment.comments[]`) tracker อื่นต้องแปลงข้อมูลให้เป็นรูปนี้ก่อน
- **ยังไม่เคยรัน flow ทั้งหมดของ skill กับ AI จริงตั้งแต่ต้นจนจบ** — สคริปต์ผ่านเทสต์และรันกับประวัติจริงของ ticket หนึ่งใบแล้ว แต่ขั้นตอนใน `SKILL.md` ยังเป็นร่างที่รอ dry-run
- ต้องการ description ที่เขียนหัวข้อเป็น `*Heading:*` หรือ `**Heading:**` และตาราง AC/EC ที่แถวขึ้นต้นด้วย `AC_nn` / `EC_nn` — ถ้า template ของ ticket ต่างไป ต้องปรับ `ROWID` / `WANTED` ใน `scripts/spec_diff.py`
- ผลจาก changelog ของ ticket ที่แก้บ่อยอาจใหญ่มาก (หลายร้อย KB) — ให้บันทึกเป็นไฟล์แล้ว query เฉพาะส่วน ไม่ใส่ทั้งก้อนใน context
- ยังไม่มีไฟล์ LICENSE

## 10. โครงสร้างไฟล์

```
tc-sync-watch/
├── SKILL.md                      ตัว skill (Usage · Acceptance Criteria · Steps · Output Template · Do Not · Next)
├── README.md                     ไฟล์นี้
├── examples/issue.sample.json    ตัวอย่างสังเคราะห์สำหรับลองสคริปต์
└── scripts/
    ├── spec_diff.py              สคริปต์คิดความต่างสุทธิ (stdlib อย่างเดียว)
    └── tests/test_spec_diff.py   unit test
```
