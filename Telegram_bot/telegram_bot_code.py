# telegram bot code

from telegram import Update  
from telegram.ext import (
    ApplicationBuilder,     
    CommandHandler,  
    ContextTypes,  
    MessageHandler,  
    filters,  
)
from telegram.ext import CallbackQueryHandler  
from telegram import InlineKeyboardButton, InlineKeyboardMarkup  

from students_class import StudentsData, normalize_email 

import os

from dotenv import load_dotenv
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")
students_file_path = os.getenv("STUDENTS_FILE_PATH")
tamhidi_cer_path = os.getenv("TAMHIDI_CERTIFICATES_PATH")
level_1_cer_path = os.getenv("LEVEL1_CERTIFICATES_PATH")
students_data = StudentsData(students_file_path)

if not TOKEN:
    raise RuntimeError("BOT_TOKEN missing in .env")
if not students_file_path:
    raise RuntimeError("STUDENTS_FILE_PATH missing in .env")
if not tamhidi_cer_path:
    raise RuntimeError("TAMHIDI_tamhidi_cer_path missing in .env")


def menu():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("التحقق من البريد", callback_data="email_check")],
        [InlineKeyboardButton("نتيجة اختبار المرحلة الأولى", callback_data="level_1_grade")],
        [InlineKeyboardButton("شهادة المرحلة الأولى", callback_data="level_1_cer")],
        [InlineKeyboardButton("شهادة المستوى التمهيدي", callback_data="tamhidi_cer")],
        [InlineKeyboardButton("إجازات مجالس السماع", callback_data="ijazat")],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data.clear()
    if update.message:
        await update.message.reply_text("اختر الخدمة التي تريدها:", reply_markup=menu())
    else:
        # when called after result via callback path
        await update.callback_query.message.reply_text("اختر الخدمة التي تريدها:", reply_markup=menu())

async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    # remove loading spinner in Telegram
    await query.answer()

    choice = query.data 
    # store the choic in user.data dct
    context.user_data["choice"] = choice
    if choice == "email_check":
        await query.message.reply_text("أرسل بريدك الالكتروني للتحقق مما إذا كان مسجلًا في المعهد")
    
    elif choice == "level_1_grade":
        await query.message.reply_text("أرسل بريدك الالكتروني المسجل في المعهد للإطلاع على نتيجتك في اختبار المستوى الأول")
    
    elif choice == "level_1_cer":
        await query.message.reply_text("أرسل بريدك الالكتروني المسجل في المعهد لطلب شهادة المرحلة الأولى")

        
    elif choice == "tamhidi_cer":
        await query.message.reply_text("أرسل بريدك الالكتروني المسجل في المعهد لطلب شهادة المستوى التمهيدي")

    elif choice == "ijazat":
        await query.message.reply_text("ستصدر إجازات مجالس السماع قريبا بإذن الله")
        context.user_data.pop('choice', None)


        
async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_input = (update.message.text or "").strip() 

    choice = context.user_data.get("choice")
    
    if not choice:
        await update.message.reply_text("يرجى اختيار خدمة من /start أولاً")
        return

    email = normalize_email(user_input)
    
    
    name = students_data.get_name_by_email(email)

    if students_data.is_blocked(email):
        context.user_data.pop('choice', None)
        return

    if choice != "email_check":
        if not name:
            correct = students_data.find_correct_email_if_wrong(email)
            if correct:
                await update.message.reply_text(f"هذا ليس بريدك المسجل في المعهد. البريد الصحيح هو: {correct}")
            else:
                await update.message.reply_text(
                    "البريد غير مسجل في بيانات المعهد.\n\n"
                    "تأكد من كتابته بصورة صحيحة، وإن استمرت المشكلة تواصل مع @Taseel_contact_bot "
                    "وأرسل اسمك وبريدك والمشكلة في رسالة واحدة."
                )
            context.user_data.pop("choice", None)
            await start(update, context)
            return
        
        
    if choice == "email_check":

        if name:
            await update.message.reply_text("البريد مسجل في المعهد")
            
        else:
            await update.message.reply_text("البريد غير مسجل في المعهد، \n\nتأكد من كتابته بصورة صحيحة وإن استمرت المشكلة تواصل مع بوت التواصل @Taseel_contact_bot\n وأرسل اسمك وبريدك الالكتروني والمشكلة التي واجهتك في رسالة واحدة")
    

    elif choice == "level_1_grade":
        grade = students_data.get_level_1_grade_by_email(email)
        status = students_data.get_level_1_status_by_email(email)
        cer_name = students_data.get_certificate_name_by_email(email)
        
        if grade is None or status == "Absent":
            await update.message.reply_text(f"الطالب\ـة {cer_name}\n\n لا توجد نتيجة مسجلة باسمكم لاختبار المرحلة الأولى مما يعني غيابكم عن الاختبار\n\nإذا كنت تعتقد أن هناك خطأ تواصل مع بوت التواصل @Taseel_contact_bot وأرسل بياناتك ومشكلتك في رسالة واحدة")
        
        elif status == "Pass":
            await update.message.reply_text(f"الطالب/ـة {cer_name}:\n\n درجتك في اختبار المرحلة الأولى هي {grade}\n نبارك لك نجاحك في المرحلة الأولى\n دونك رابط قناة المرحلة الثانية\n https://t.me/+vWT97s9guydjMDZk\n\n يمنع مشاركة الرابط بأي صورة، سواء بإرساله أو التقاط صورة للشاشة يظهر فيها الرابط")
        
        elif status == "Fail":
            await update.message.reply_text(f"الطالب/ـة {cer_name}:\n\n درجتك في اختبار المرحلة الأولى هي {grade}\n\nنتمنى لكم حظًا أوفر ونسأل الله أن ييسر أمركم\n وننتظركم في الدفعة القادمة بإذن الله")



    elif choice == "level_1_cer":
        
        cer_ID = students_data.get_Tamhidi_certificate_id_by_email(email)
        if cer_ID is None:
            await update.message.reply_text("لا توجد شهادة مرتبطة بهذا البريد.")
        else:
            cer_path = os.path.join(level_1_cer_path, f"{cer_ID}.pdf")
            if os.path.exists(cer_path):
                await update.message.reply_text("تم العثور على شهادتك وجاري إرسالها ... قد يستغرق هذا بعض الوقت")
                try:
                    with open(cer_path, "rb") as f:
                        await update.message.reply_document(document=f)
                        await update.message.reply_text("إذا كان هناك خطأ في الاسم وترغب في تغييره فقم بنسخ هذه الرسالة وملئها وإرسالها لبوت التواصل @Taseel_contact_bot\n\n ملاحظة: أي رسالة أخرى غير هذه لن تعتمد في تعديل الاسم\n\n\n الرسالة (قم بملء الأماكن المخصصة)\n\n ✍️الاسم كما تريده في الشهادة: قم بكتابة اسمك هنا\n\n 📨البريد الالكتروني: قم بكتابة البريد الالكتروني المسجل في المعهد هنا ")
                except Exception:
                    await update.message.reply_text("حدث خطأ أثناء إرسال الملف. حاول لاحقًا.")
            else:
                await update.message.reply_text("لم يتم العثور على الشهادة.")

    elif choice == "tamhidi_cer":

        cer_ID = students_data.get_Tamhidi_certificate_id_by_email(email)
        if cer_ID is None:
            await update.message.reply_text("لا توجد شهادة مرتبطة بهذا البريد.")
        else:
            cer_path = os.path.join(tamhidi_cer_path, f"{cer_ID}.pdf")
            if os.path.exists(cer_path):
                await update.message.reply_text("تم العثور على شهادتك وجاري إرسالها ... قد يستغرق هذا بعض الوقت")
                try:
                    with open(cer_path, "rb") as f:
                        await update.message.reply_document(document=f)
                except Exception:
                    await update.message.reply_text("حدث خطأ أثناء إرسال الملف. حاول لاحقًا.")
            else:
                await update.message.reply_text("لم يتم العثور على الشهادة.")

    elif choice == "ijazat":
        await update.message.reply_text("ستصدر إجازات مجالس السماع قريبا بإذن الله")

    
    context.user_data.pop('choice', None)
    await start(update, context)


if __name__ == "__main__": 
    app = ApplicationBuilder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))
    print("BOT IS RUNNING....")
    app.run_polling()