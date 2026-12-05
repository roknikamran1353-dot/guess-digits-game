بازی حدس اعداد - نسخه ۳

امکانات نسخه ۳:
- انتخاب طول عدد از ۴ تا ۹ رقم
- انتخاب سطح آسان/معمولی/سخت با ۲۰/۱۰/۵ فرصت
- نام‌گذاری بازیکن
- جدول رتبه‌بندی محلی بر اساس تعداد برد و میانگین حدس در بردها
- ثبت تا ۲۰۰ نتیجه در حافظه برنامه
- نمایش بازی‌های اخیر
- افکت رنگی هنگام اعلام نتیجه
- پشتیبانی اختیاری از فایل صوتی win.wav و lose.wav

قانون امتیاز:
صورت = تعداد ارقام مشترک
مخرج = تعداد ارقام مشترک در جایگاه صحیح
مثال: عدد مخفی ۱۲۳۴ و حدس ۱۳۲۵ => ۳/۱

ساخت APK در Ubuntu یا WSL:
1) نصب وابستگی‌ها:
sudo apt update
sudo apt install -y git zip unzip openjdk-17-jdk python3-pip python3-venv \
  autoconf libtool pkg-config zlib1g-dev libncurses5-dev libncursesw5-dev \
  libtinfo5 cmake libffi-dev libssl-dev

2) در پوشه پروژه:
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install buildozer
buildozer android debug

APK ساخته‌شده معمولاً در پوشه bin قرار می‌گیرد.
در اولین اجرا، دریافت Android SDK/NDK به اینترنت و فضای ذخیره‌سازی نیاز دارد.

صدا:
اگر خواستید صدای واقعی برد/باخت اضافه کنید، دو فایل WAV با نام‌های win.wav و lose.wav داخل پوشه assets قرار دهید.
این نسخه بدون فایل صوتی نیز اجرا می‌شود؛ افکت رنگی نتیجه فعال است.

توجه:
رتبه‌بندی در این نسخه روی همان دستگاه ذخیره می‌شود و آنلاین/بین چند گوشی مشترک نیست.
این فایل ZIP پروژه است، نه APK نهایی.
