import os
import subprocess
import sys
import customtkinter

def build():
    python_exe = sys.executable
    project_dir = os.path.dirname(os.path.abspath(__file__))
    
    # مسار مكتبة customtkinter
    ctk_path = os.path.dirname(customtkinter.__file__)
    
    # مسار الأصول (الأيقونة)
    assets_path = os.path.join(project_dir, "assets")
    icon_file = os.path.join(assets_path, "logo.ico")
    
    print(f"--- Starting Build Process ---")
    print(f"Python: {python_exe}")
    print(f"Project: {project_dir}")
    print(f"CustomTkinter: {ctk_path}")
    print(f"Assets: {assets_path}")
    print(f"Icon: {icon_file} (exists: {os.path.exists(icon_file)})")

    # التثبيت المسبق لـ PyInstaller و Pillow لو مش موجودين
    try:
        import PyInstaller
    except ImportError:
        print("Installing PyInstaller...")
        subprocess.check_call([python_exe, "-m", "pip", "install", "pyinstaller"])
        
    try:
        from PIL import Image
    except ImportError:
        print("Installing Pillow...")
        subprocess.check_call([python_exe, "-m", "pip", "install", "Pillow"])

    # معالجة الأيقونة للتأكد إنها بصيغة ICO صحيحة (عشان لو كانت صورة متسمية غلط)
    if os.path.exists(icon_file):
        try:
            from PIL import Image
            img = Image.open(icon_file)
            img.save(icon_file, format='ICO', sizes=[(256, 256)])
            print("OK! Icon optimized and validated")
        except Exception as e:
            print(f"Watch out! Icon warning: {e}")

    # أمر التحويل
    cmd = [
        python_exe, "-m", "PyInstaller",
        "--noconsole",
        "--onefile",
        f"--add-data={ctk_path};customtkinter/",
        f"--add-data={assets_path};assets/",
        "--name=PDF_to_Excel_Converter",
    ]
    
    # إضافة الأيقونة لو موجودة
    if os.path.exists(icon_file):
        cmd.append(f"--icon={icon_file}")
        print(f"OK! Icon will be included")
    else:
        print(f"Warning: Icon not found at {icon_file}")
    
    cmd.append(os.path.join(project_dir, "main.py"))

    print(f"\nRunning: {' '.join(cmd)}\n")
    subprocess.check_call(cmd, cwd=project_dir)
    
    print("\n" + "="*50)
    print("DONE! Your app is in the 'dist' folder.")
    print(f"   {os.path.join(project_dir, 'dist', 'PDF_to_Excel_Converter.exe')}")
    print("="*50)

if __name__ == "__main__":
    build()
