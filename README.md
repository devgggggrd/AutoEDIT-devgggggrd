# AutoEdit by gggggrd_

สกิลให้ AI ตัดคลิปขายของแนวตั้ง (TikTok / Reels / Shorts) จากฟุตที่ถ่ายด้วยมือถือ แบบสายนายหน้า (affiliate) ไทย

**สิ่งที่สกิลทำ:**
- ตัดช่วงเงียบให้กระชับ
- ซูมเข้า-ออก และใส่ทรานซิชันซูมเบลอ
- ใส่ป้ายข้อความเหลืองกับซับไทยตลอดคลิป
- ใส่ไอคอนจาก Flaticon และเสียงเอฟเฟกต์จาก Mixkit
- แก้สีซีดจากวิดีโอ HDR ของ iPhone
- ตรวจผลก่อนส่ง

ใช้ได้กับ AI ที่รองรับ Agent Skills (ไฟล์ `SKILL.md`) เช่น Claude Code, OpenAI Codex, Google Antigravity สำหรับ AI ตัวอื่น ให้มันอ่าน `AGENTS.md`

> ทดสอบสคริปต์แล้วบน Linux กับ Claude Code บนคลาวด์ ส่วน Codex, Antigravity, macOS และ Windows ยังไม่ได้ทดสอบจริง

## วิธีใช้
1. ติดตั้งสกิล (ดูหัวข้อถัดไป)
2. สั่ง AI เช่น: "ตัดคลิปนี้ให้หน่อย ตามบทนี้ <วางบท> ฟุตอยู่ที่ <ลิงก์ Google Drive>"
3. AI จะถามสิ่งที่ไม่ชัด แล้วตัดดราฟต์แรกส่งให้ดู พร้อมบอกว่าตรวจอะไรไปแล้ว

## ติดตั้ง

ดาวน์โหลดโปรเจกต์ก่อน:
```bash
git clone https://github.com/devgggggrd/AutoEDIT-devgggggrd.git
```

จากนั้นคัดลอกโฟลเดอร์ `AutoEdit by gggggrd_` ไปไว้ในที่เก็บสกิลของ AI ที่ใช้ แล้วตั้งชื่อเป็น `autoedit`

**Claude Code**
```bash
mkdir -p ~/.claude/skills && cp -r "AutoEDIT-devgggggrd/AutoEdit by gggggrd_" ~/.claude/skills/autoedit
```

**OpenAI Codex**
```bash
mkdir -p ~/.codex/skills && cp -r "AutoEDIT-devgggggrd/AutoEdit by gggggrd_" ~/.codex/skills/autoedit
```
(เอกสาร Codex บางหน้าใช้ `~/.agents/skills` แทน ถ้า Codex ไม่เห็นสกิล ให้ลองที่นั่น)

**Google Antigravity**
```bash
mkdir -p ~/.gemini/antigravity/skills && cp -r "AutoEDIT-devgggggrd/AutoEdit by gggggrd_" ~/.gemini/antigravity/skills/autoedit
```
(หรือใส่ในโปรเจกต์ที่ `.agents/skills/autoedit`)

**AI ตัวอื่น:** เปิดโฟลเดอร์ `AutoEDIT-devgggggrd` ใน AI ตัวนั้น แล้วสั่งให้อ่าน `AGENTS.md`

### ติดตั้งโปรแกรมที่สกิลต้องใช้ (ครั้งเดียว)
```bash
bash ~/.claude/skills/autoedit/scripts/setup.sh
```
(เปลี่ยน path ให้ตรงกับที่คัดลอกสกิลไว้ หรือสั่ง AI ให้รันให้ก็ได้)

สคริปต์ติดตั้งจะลงของพวกนี้:
- **ffmpeg:** ตัดต่อ
- **faster-whisper:** ถอดเสียงไทย ครั้งแรกจะโหลดโมเดลประมาณ 3GB
- **gdown:** ดาวน์โหลดจาก Google Drive
- **ฟอนต์ Kanit**
- **ไอคอน Flaticon UIcons**
- **เสียงเอฟเฟกต์ Mixkit:** 3 เสียง

ทั้งหมดเก็บไว้ที่ `~/.autoedit`

ต้องมี Python 3, Node.js (npm) และ curl ในเครื่องก่อน ถ้าใช้ Windows ให้ใช้ผ่าน WSL

## ข้อควรรู้
- **ไอคอน Flaticon:** แบบฟรีต้องใส่เครดิต ให้ใส่บรรทัด `Icons: Uicons by Flaticon` ในแคปชัน
- **เสียง Mixkit:** เช็คเงื่อนไขที่ https://mixkit.co/license/
- **Pixabay:** บล็อกการดาวน์โหลดอัตโนมัติ ถ้าอยากใช้เสียงจาก Pixabay ให้ดาวน์โหลดเองแล้วส่งไฟล์ให้ AI
- **ถอดเสียงไทย:** สะกดผิดได้ AI จะถามคำที่ไม่แน่ใจ
- **AI ฟังเสียงไม่ได้:** ความดังเอฟเฟกต์และปากตรงเสียง ต้องให้คนเช็ค
- **ราคา ยอดขาย และคำกล่าวอ้าง:** ต้องตรงกับหน้าร้านและของจริงในวันโพสต์

## โครงสร้าง
```
AGENTS.md                    คำแนะนำสำหรับ AI ที่ไม่รองรับสกิล
AutoEdit by gggggrd_/
  SKILL.md                   ขั้นตอนทำงานของสกิล
  references/style.md        สไตล์การตัด
  examples/plan_example.json ตัวอย่างแผนตัดคลิป 29 วินาที
  scripts/
    setup.sh                 ติดตั้งโปรแกรม
    fetch.sh                 ดาวน์โหลดฟุตจาก Google Drive
    probe.py                 ดูข้อมูลไฟล์ + ภาพย่อทุกวินาที
    transcribe.py            ถอดเสียงพร้อมเวลา + ช่วงเงียบ
    icon.py                  ทำไอคอนจาก Flaticon UIcons
    sfx.sh                   ดาวน์โหลดเสียงจาก Mixkit
    render.py                ตัดต่อจากไฟล์แผน
    check.py                 ตรวจไฟล์ที่ตัดเสร็จ
```
