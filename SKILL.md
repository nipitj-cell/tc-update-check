---
name: eng-spec-change-watch
description: >
  Use when the team wants to know whether tickets that already have test cases were changed
  since the last check — description edits to AC / EC / business rules, and new comments.
  Triggered by /eng-spec-change-watch or when a QA asks "did the spec change since we wrote the TCs?".
  Covers: finding changed tickets, computing the net AC/EC/business-rule diff from the ticket
  history, reporting who changed what, and handing the chosen tickets to the TC-prep skill.
  Do NOT use for: writing or editing test cases (use the project's TC-writing skill),
  filing bugs (use the project's bug-filing skill), or reviewing TC quality (use the project's TC-review skill).
---

# eng-spec-change-watch — Spec change sweep for tickets with test cases

ใช้สำหรับกวาด ticket ที่ทำ test case ไปแล้ว เพื่อหาว่า spec (AC / EC / business rules) เปลี่ยนหลังจากเขียน TC หรือไม่ แล้วรายงานให้คนตัดสินใจว่าจะอัปเดต TC ตัวไหน — skill นี้ **อ่านอย่างเดียว** ไม่แก้ TC, ticket, ชีท หรือช่องทางแชทเอง

## Usage

```
/eng-spec-change-watch [since]
```

ตัวอย่าง: `/eng-spec-change-watch 7d` · `/eng-spec-change-watch 2026-12-15` · ไม่ใส่ `since` = นับจากรอบตรวจล่าสุดของแต่ละ ticket

## สกิลนี้ทำอะไรบ้าง

- อ่านรายการ ticket ที่มี TC แล้วจากตารางติดตามของ project
- ค้นว่า ticket ไหนมีการอัปเดตตั้งแต่ช่วงเวลาที่กำหนด
- ดึงประวัติการแก้ไขและคอมเมนต์ของ ticket ที่ถูกอัปเดต แล้วคำนวณความต่างสุทธิของ AC / EC / business rules ด้วย `scripts/spec_diff.py`
- รายงานเป็นตาราง: ticket · สิ่งที่เปลี่ยนสุทธิ · ใครแก้ · คอมเมนต์ใหม่ · การเปลี่ยนอื่น (สถานะ ฯลฯ)
- ส่ง ticket ที่คนเลือกต่อให้ skill เขียน/อัปเดต TC ของ project

## Acceptance Criteria

- [ ] ระบุช่วงเวลา (`since`) ที่ใช้ในรายงานทุกครั้ง และไม่ได้เดาเอง
- [ ] ticket ที่ถูกรายงานว่า "AC/EC เปลี่ยน" ทุกใบ มีรายการ `changes` จาก `spec_diff.py` รองรับ
- [ ] การแก้ที่หักล้างกันเอง (แก้แล้วแก้กลับ) หรือแก้แค่ช่องว่าง/การจัดรูปแบบ ไม่ถูกนับเป็นการเปลี่ยน
- [ ] ชื่อผู้แก้ที่ติดป้ายบทบาท (เช่น PO) มาจากค่าตั้งของ project เท่านั้น ไม่ได้เดา
- [ ] ticket ที่สถานะปิดงานแล้ว (กลุ่มสถานะ Done) ไม่ถูกหยิบมากวาดและไม่ปรากฏในรายงาน — รายงานแจ้งแค่จำนวนที่ข้าม
- [ ] ไม่มีการเขียน/แก้ ticket, TC, ชีท หรือโพสต์ข้อความใดๆ ในขั้นตอนของ skill นี้
- [ ] unit test ของสคริปต์ผ่าน: รัน `python3 -I -m unittest discover -s scripts/tests` ในโฟลเดอร์ skill

## Steps

### 1. กำหนดขอบเขตและช่วงเวลา

- อ่านตารางติดตาม TC ของ project (`TODO: กำหนดตาม project` — ที่อยู่ของตาราง และคอลัมน์ ticket / ลิงก์ TC / ช่องทางรีวิวเดิม) เลือกเฉพาะแถวที่มี TC แล้ว ไม่พบตาราง = ถามผู้ใช้หนึ่งครั้ง ห้ามเดา
- ช่วงเวลา `since` = ค่าที่ผู้ใช้ให้ มิฉะนั้นเวลาตรวจล่าสุดของ ticket นั้น มิฉะนั้น **ถามผู้ใช้หนึ่งครั้ง** (เสนอ 7 วัน) ห้ามเดาวันที่
- อ่านค่าตั้งของ project: บัญชีผู้ใช้ของ PO (`<po-account-id>`) และชื่อ section เพิ่มเติมของ ticket template ที่ต้องติดตาม (ส่งผ่าน `--section "<หัวข้อ>=<ชื่อ>"`)

### 2. หา ticket ที่มีการอัปเดต

ค้น ticket ในรายการจากขั้น 1 ที่ `updated` ตั้งแต่ `since` ที่เก่าสุด **และสถานะปัจจุบันยังไม่ Done** (JQL: `statusCategory != Done` — `TODO: กำหนดตาม project` ถ้าทีมนับสถานะอื่นเป็น "ปิดงาน" ด้วย) แบ่งหน้าถ้าผลเกินหนึ่งหน้า

- ticket ที่ Done แล้ว **ไม่หยิบมาทำ**: ไม่ดึง changelog ไม่สแกน ไม่รายงานเนื้อหา แม้จะถูกแก้ในช่วงนั้น (รวมถึงที่เพิ่งถูกย้ายเป็น Done ในช่วงนั้น) — นับจำนวนที่ข้ามไว้รายงานบรรทัดเดียว (นับด้วยคำค้นเดียวกันแต่ `statusCategory = Done`)
- ticket ที่ไม่อยู่ในผลค้นถือว่าไม่เปลี่ยน — รายงานจำนวนด้วย

### 3. อ่านสิ่งที่เปลี่ยนของแต่ละ ticket

1. ดึง ticket พร้อมประวัติการแก้ไข (changelog) และคอมเมนต์ — ผลมักใหญ่ ให้บันทึกเป็นไฟล์ JSON แล้วอ่านเฉพาะส่วนที่ต้องใช้ด้วยเครื่องมือ query JSON ห้ามอ่านทั้งไฟล์
2. รันสคริปต์:

   ```
   python3 -I <โฟลเดอร์ skill>/scripts/spec_diff.py scan --file <issue.json> --since <ISO time>
   ```

   สคริปต์เทียบ description "ก่อนการแก้ครั้งแรกในช่วง" กับ "ล่าสุด" (ความต่างสุทธิ) และคืน `changes` (AC_xx / EC_xx: added · removed · modified, และ block ของ business rules / precondition / section เพิ่มเติม), `editors`, `comments`
3. อ่านการเปลี่ยนสถานะ, ชื่อ ticket และฟิลด์สถานะรายละเอียดของ ticket จาก changelog เดียวกัน

### 4. รายงาน แล้วหยุดรอคน

ตารางภาษาไทย หนึ่งแถวต่อ ticket ที่มีอะไรเปลี่ยน ตาม Output Template ด้านล่าง

- ชื่อผู้แก้ = ชื่อที่แสดง · ใส่ `(PO)` เฉพาะเมื่อ account ตรงกับ `<po-account-id>` ที่ project ตั้งไว้ · คนอื่นแสดงเป็นชื่อเฉย ๆ ห้ามติดป้าย dev/PO จากการเดา
- แก้ที่สุทธิแล้วไม่เปลี่ยน หรือแตะเฉพาะ section นอก AC / EC / business rules → แสดงแยกเป็น "ไม่กระทบ AC/EC" ให้คนตัดสินใจ
- คอมเมนต์: แสดงจำนวนและชื่อผู้เขียน เปิดอ่านเนื้อหาเมื่อผู้ใช้ขอเท่านั้น
- ticket ที่ไม่มีช่องทางรีวิวเดิมในตารางติดตาม → ระบุในแถวนั้น
- ถามหนึ่งครั้ง: "จะ update TC ตัวไหนบ้าง?" ไม่มีอะไรเปลี่ยน → แจ้งแล้วจบ
- บันทึกเวลาเริ่มกวาดของ ticket ที่รายงานแล้ว (`TODO: กำหนดที่เก็บตาม project`) หลังแสดงตารางเท่านั้น

### 5. ส่งต่อ

สำหรับ ticket ที่ผู้ใช้เลือก ให้รัน skill เขียน/อัปเดต TC ของ project ทีละ ticket ตามขั้นตอนของ skill นั้น (รวมการขออนุมัติ draft ก่อนเขียน) ถ้า project มีช่องทางรีวิว TC เดิมของ ticket (เช่น thread) ให้แจ้งการอัปเดตที่นั่นหลังอัปเดต TC เสร็จ โดยแสดงข้อความและปลายทางให้ผู้ใช้ยืนยันก่อนส่งทุกครั้ง

## Output Template

**ช่วงเวลา:** `since` = <ค่าที่ใช้> · ตรวจ <N> ticket · พบการอัปเดต <M> ticket

| Ticket | AC/EC/BR เปลี่ยนสุทธิ | ใครแก้ | คอมเมนต์ใหม่ | อื่นๆ |
|---|---|---|---|---|
| <KEY-1> | AC_03 แก้ · EC_04 เพิ่ม · BR เปลี่ยน | <ชื่อ> (PO) | 2 (<ชื่อ>, <ชื่อ>) | สถานะ → <สถานะใหม่> |
| <KEY-2> | — (ไม่กระทบ AC/EC: section "<ชื่อ>" เปลี่ยน) | <ชื่อ> | 0 | — |

**ไม่มีการเปลี่ยน:** <N−M> ticket · **ข้ามเพราะ Done แล้ว:** <D> ticket

## Do Not

- NEVER เขียนหรือแก้ TC, ticket, ตารางติดตาม หรือโพสต์ข้อความจากขั้น 1–4 **เพราะ** skill นี้เป็นขั้นตรวจจับ การตัดสินใจและการเขียนเป็นของคนและ skill TC
- NEVER เรียกว่า "AC/EC เปลี่ยน" โดยไม่มี `changes` จากสคริปต์ของ ticket นั้น **เพราะ** จำนวนครั้งที่แก้ไม่ใช่หลักฐานว่าเนื้อหาเปลี่ยน
- NEVER เดาช่วงเวลา หรือเดาบทบาทของผู้แก้ **เพราะ** ผลผิดทำให้ตัดสินใจอัปเดต TC ผิดตัว
- NEVER หยิบ ticket ที่ Done แล้วมากวาดหรือเสนอให้อัปเดต TC **เพราะ** งานปิดแล้ว การเปลี่ยน spec ภายหลังไม่ต้องตามด้วย TC ใหม่ในรอบนี้ (ถ้าผู้ใช้สั่งชื่อ ticket นั้นเองจึงทำได้)
- NEVER ใส่ค่าของ project (URL, ID บัญชี, ชื่อตาราง) ลงในไฟล์ skill นี้ **เพราะ** เป็น template ใช้ร่วมกันทุก project

## Next

| สถานะ | Next Step |
|-------|-----------|
| มี ticket ที่ผู้ใช้เลือกอัปเดต TC | → skill เขียน/อัปเดต TC ของ project (`TODO: กำหนดตาม project`) |
| ไม่มีอะไรเปลี่ยน / ผู้ใช้ไม่เลือก | จบ — รันใหม่เมื่อมี ticket อัปเดต |
