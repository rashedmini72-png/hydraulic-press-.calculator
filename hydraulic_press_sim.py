import math


def validate_positive(value: float, name: str) -> None:
    """يتحقق أن القيمة المدخلة رقم حقيقي موجب أكبر من الصفر."""
    # رفض القيم غير الرقمية (NaN/Inf) أو الصفرية أو السالبة
    if math.isnan(value) or math.isinf(value) or value <= 0:
        raise ValueError(f"القيمة '{name}' يجب أن تكون عدداً موجباً أكبر من الصفر.")


def calculate_piston_area_m2(bore_diameter_mm: float) -> float:
    """يحسب مساحة مقطع المكبس بوحدة m^2 من القطر الداخلي بوحدة mm: A = pi * (d^2) / 4."""
    validate_positive(bore_diameter_mm, "القطر الداخلي للمكبس (mm)")
    # تحويل القطر من مليمتر إلى متر
    diameter_m = bore_diameter_mm / 1000.0
    # تطبيق معادلة مساحة الدائرة بالمتر المربع
    return math.pi * (diameter_m ** 2) / 4.0


def calculate_force_kn(pressure_bar: float, area_m2: float) -> float:
    """يحسب قوة الكبس بوحدة kN من الضغط بوحدة bar والمساحة بوحدة m^2: F = P_Pa * A / 1000."""
    validate_positive(pressure_bar, "الضغط التشغيلي (bar)")
    validate_positive(area_m2, "مساحة المكبس (m^2)")
    # تحويل الضغط من bar إلى Pascal (1 bar = 100,000 Pa)
    pressure_pa = pressure_bar * 1e5
    # حساب القوة بالنيوتن ثم تحويلها إلى كيلو نيوتن
    force_n = pressure_pa * area_m2
    return force_n / 1000.0


def calculate_required_pressure_bar(target_force_kn: float, area_m2: float) -> float:
    """يحسب الضغط المطلوب بوحدة bar لتحقيق قوة مستهدفة بوحدة kN: P_req = (F_N / A) / 1e5."""
    validate_positive(target_force_kn, "القوة المطلوبة (kN)")
    validate_positive(area_m2, "مساحة المكبس (m^2)")
    # تحويل القوة المستهدفة من kN إلى N وحساب الضغط بالباسكال ثم bar
    force_n = target_force_kn * 1000.0
    pressure_pa = force_n / area_m2
    return pressure_pa / 1e5


def calculate_flow_rate_l_min(area_m2: float, velocity_mm_s: float) -> float:
    """يحسب معدل التدفق الحجمي بوحدة L/min من المساحة (m^2) والسرعة (mm/s): Q = A * v_m_s * 60000."""
    validate_positive(area_m2, "مساحة المكبس (m^2)")
    validate_positive(velocity_mm_s, "سرعة المكبس (mm/s)")
    # تحويل السرعة من mm/s إلى m/s
    velocity_m_s = velocity_mm_s / 1000.0
    # حساب التدفق بالمتر المكعب/ثانية ثم تحويله إلى لتر/دقيقة (1 m^3/s = 60,000 L/min)
    flow_m3_s = area_m2 * velocity_m_s
    return flow_m3_s * 60000.0


def compute_hydraulic_metrics(
    bore_diameter_mm: float,
    pressure_bar: float,
    velocity_mm_s: float,
    target_force_kn: float | None = None,
) -> dict:
    """يجمع الحسابات الهندسية الأساسية للمكبس الهيدروليكي ويعيد قاموساً بالنتائج والوحدات."""
    # حساب المساحة والقوة ومعدل التدفق
    area_m2 = calculate_piston_area_m2(bore_diameter_mm)
    force_kn = calculate_force_kn(pressure_bar, area_m2)
    flow_l_min = calculate_flow_rate_l_min(area_m2, velocity_mm_s)

    metrics = {
        "bore_diameter_mm": bore_diameter_mm,
        "area_m2": area_m2,
        "area_cm2": area_m2 * 1e4,
        "pressure_bar": pressure_bar,
        "force_kn": force_kn,
        "force_tons": force_kn / 9.80665,
        "velocity_mm_s": velocity_mm_s,
        "flow_l_min": flow_l_min,
    }

    # حساب الضغط المطلوب فقط إذا طلب المستخدم قوة مستهدفة
    if target_force_kn is not None:
        metrics["target_force_kn"] = target_force_kn
        metrics["required_pressure_bar"] = calculate_required_pressure_bar(target_force_kn, area_m2)

    return metrics


def format_output(metrics: dict) -> str:
    """ينسق نتائج الحسابات مع الوحدات الهندسية في نص واضح للطباعة."""
    lines = [
        "=== نتائج حسابات المكبس الهيدروليكي ===",
        f"القطر الداخلي للمكبس: {metrics['bore_diameter_mm']:.2f} mm",
        f"مساحة المكبس: {metrics['area_m2']:.6f} m^2 ({metrics['area_cm2']:.2f} cm^2)",
        f"الضغط التشغيلي: {metrics['pressure_bar']:.2f} bar",
        f"قوة الكبس الناتجة: {metrics['force_kn']:.2f} kN ({metrics['force_tons']:.2f} ton)",
        f"سرعة المكبس: {metrics['velocity_mm_s']:.2f} mm/s",
        f"معدل التدفق المطلوب: {metrics['flow_l_min']:.2f} L/min",
    ]
    if "required_pressure_bar" in metrics:
        lines.append(
            f"الضغط المطلوب لتحقيق {metrics['target_force_kn']:.2f} kN: "
            f"{metrics['required_pressure_bar']:.2f} bar"
        )
    return "\n".join(lines)


def read_number(prompt: str) -> float:
    """يقرأ رقماً من المستخدم ويعيد الطلب إذا كان الإدخال غير رقمي."""
    while True:
        user_input = input(prompt).strip()
        try:
            return float(user_input)
        except ValueError:
            print("مدخل غير صحيح: يرجى إدخال رقم فقط.")


def main() -> None:
    """نقطة البداية: يستقبل مدخلات المستخدم ويشغل الحسابات ويطبع التقرير."""
    try:
        # قراءة المدخلات الهندسية الأساسية
        bore_mm = read_number("أدخل القطر الداخلي للمكبس (mm): ")
        pressure_bar = read_number("أدخل الضغط الهيدروليكي (bar): ")
        velocity_mm_s = read_number("أدخل سرعة المكبس (mm/s): ")

        # سؤال المستخدم عن حساب الضغط المطلوب لقوة محددة
        choice = input("حساب الضغط المطلوب لقوة معينة؟ (y/n): ").strip().lower()
        target_force = read_number("أدخل القوة المستهدفة (kN): ") if choice == "y" else None

        # تنفيذ الحسابات وطباعة النتائج
        metrics = compute_hydraulic_metrics(bore_mm, pressure_bar, velocity_mm_s, target_force)
        print(format_output(metrics))
    except ValueError as exc:
        print(f"خطأ في المدخلات: {exc}")


if __name__ == "__main__":
    main()
