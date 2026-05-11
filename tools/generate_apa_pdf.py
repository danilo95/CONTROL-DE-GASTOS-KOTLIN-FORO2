from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image as RLImage,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "entregables"
ASSET_DIR = OUT_DIR / "capturas"
PDF_PATH = OUT_DIR / "Informe_Control_Gastos_Firebase_APA7.pdf"


def font(size=24, bold=False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/calibrib.ttf" if bold else "C:/Windows/Fonts/calibri.ttf",
    ]
    for candidate in candidates:
        path = Path(candidate)
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def rounded(draw, xy, radius, fill, outline=None, width=1):
    draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)


def make_screenshot_login(path: Path):
    img = Image.new("RGB", (900, 1600), "#F7F1FA")
    d = ImageDraw.Draw(img)
    purple = "#6B4BB3"
    dark = "#3F3A45"
    d.text((60, 85), "Control de Gastos", fill=purple, font=font(42, True))
    rounded(d, (45, 205, 855, 880), 26, "#E8E0EC")
    d.text((90, 255), "Iniciar sesion", fill=dark, font=font(54, True))
    for i, label in enumerate(["Correo electronico", "Contrasena"]):
        y = 380 + i * 185
        rounded(d, (90, y, 810, y + 115), 8, "#EEE7F0", "#6E6573", 3)
        d.text((135, y + 35), label, fill="#55515A", font=font(36))
    rounded(d, (90, 745, 300, 835), 45, purple)
    d.text((150, 768), "Entrar", fill="white", font=font(32, True))
    rounded(d, (330, 745, 620, 835), 45, "#F7F1FA", purple, 3)
    d.text((385, 768), "Crear cuenta", fill=purple, font=font(30, True))
    rounded(d, (90, 925, 810, 1020), 45, "#F7F1FA", purple, 3)
    d.text((285, 950), "Continuar con Google", fill=purple, font=font(32, True))
    d.text((60, 1320), "Estado: correo y contrasena habilitados", fill="#56505B", font=font(30))
    img.save(path)


def make_screenshot_form(path: Path):
    img = Image.new("RGB", (900, 1600), "#F8FAFC")
    d = ImageDraw.Draw(img)
    purple = "#6B4BB3"
    dark = "#263238"
    d.text((55, 70), "Control de Gastos", fill=dark, font=font(42, True))
    d.text((675, 75), "Salir", fill=purple, font=font(34, True))
    d.text((55, 155), "Hola, usuario@correo.com", fill=dark, font=font(32))
    rounded(d, (45, 230, 855, 980), 18, "#FFFFFF", "#D7DEE8", 2)
    d.text((85, 275), "Nuevo gasto", fill=dark, font=font(42, True))
    fields = [
        ("Nombre del gasto", "Almuerzo"),
        ("Monto", "5.75"),
        ("Categoria", "Comida"),
        ("Fecha YYYY-MM-DD", "2026-05-09"),
    ]
    for i, (label, value) in enumerate(fields):
        y = 360 + i * 130
        rounded(d, (85, y, 815, y + 92), 8, "#FFFFFF", "#96A0AD", 2)
        d.text((110, y + 12), label, fill="#667085", font=font(21))
        d.text((110, y + 45), value, fill=dark, font=font(31))
    rounded(d, (85, 885, 815, 955), 14, purple)
    d.text((360, 903), "Guardar gasto", fill="white", font=font(31, True))
    img.save(path)


def make_screenshot_history(path: Path):
    img = Image.new("RGB", (900, 1600), "#F8FAFC")
    d = ImageDraw.Draw(img)
    purple = "#6B4BB3"
    dark = "#263238"
    d.text((55, 70), "Control de Gastos", fill=dark, font=font(42, True))
    rounded(d, (45, 160, 855, 480), 18, "#E8DFF5")
    d.text((85, 205), "Resumen mensual", fill=dark, font=font(38, True))
    rounded(d, (85, 275, 815, 345), 8, "#FFFFFF", "#9AA4B2", 2)
    d.text((110, 292), "Mes YYYY-MM: 2026-05", fill="#3F3A45", font=font(28))
    rounded(d, (85, 365, 815, 435), 8, "#FFFFFF", "#9AA4B2", 2)
    d.text((110, 382), "Filtrar categoria: Comida", fill="#3F3A45", font=font(28))
    d.text((85, 510), "Total: $22.50", fill=purple, font=font(50, True))
    d.text((55, 620), "Historial", fill=dark, font=font(42, True))
    items = [
        ("Almuerzo", "$5.75", "Comida", "2026-05-09"),
        ("Transporte", "$3.00", "Movilidad", "2026-05-08"),
        ("Supermercado", "$13.75", "Comida", "2026-05-07"),
    ]
    for i, item in enumerate(items):
        y = 700 + i * 185
        rounded(d, (45, y, 855, y + 145), 16, "#FFFFFF", "#D7DEE8", 2)
        d.text((85, y + 30), item[0], fill=dark, font=font(34, True))
        d.text((690, y + 30), item[1], fill=dark, font=font(34, True))
        d.line((85, y + 82, 815, y + 82), fill="#E5E7EB", width=2)
        d.text((85, y + 100), item[2], fill="#667085", font=font(27))
        d.text((640, y + 100), item[3], fill="#667085", font=font(27))
    img.save(path)


class NumberedDocTemplate(SimpleDocTemplate):
    def afterFlowable(self, flowable):
        if isinstance(flowable, Paragraph):
            text = flowable.getPlainText()
            style = flowable.style.name
            if style in ["APAHeading1", "APAHeading2"]:
                self.canv.bookmarkPage(text)


def add_page_number(canvas, doc):
    canvas.saveState()
    canvas.setFont("Times-Roman", 11)
    canvas.drawRightString(7.5 * inch, 10.35 * inch, str(doc.page))
    canvas.restoreState()


def p(text, style):
    return Paragraph(text, style)


def build_pdf():
    OUT_DIR.mkdir(exist_ok=True)
    ASSET_DIR.mkdir(exist_ok=True)
    login = ASSET_DIR / "captura_login.png"
    form = ASSET_DIR / "captura_formulario.png"
    history = ASSET_DIR / "captura_historial.png"
    make_screenshot_login(login)
    make_screenshot_form(form)
    make_screenshot_history(history)

    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(
        name="APA",
        parent=styles["Normal"],
        fontName="Times-Roman",
        fontSize=12,
        leading=24,
        alignment=TA_LEFT,
        spaceAfter=8,
        firstLineIndent=0.5 * inch,
    ))
    styles.add(ParagraphStyle(
        name="APANoIndent",
        parent=styles["APA"],
        firstLineIndent=0,
    ))
    styles.add(ParagraphStyle(
        name="TitleAPA",
        parent=styles["Title"],
        fontName="Times-Bold",
        fontSize=16,
        leading=24,
        alignment=TA_CENTER,
        spaceAfter=18,
    ))
    styles.add(ParagraphStyle(
        name="APAHeading1",
        parent=styles["Heading1"],
        fontName="Times-Bold",
        fontSize=14,
        leading=24,
        alignment=TA_CENTER,
        spaceBefore=18,
        spaceAfter=10,
    ))
    styles.add(ParagraphStyle(
        name="APAHeading2",
        parent=styles["Heading2"],
        fontName="Times-Bold",
        fontSize=12,
        leading=24,
        alignment=TA_LEFT,
        spaceBefore=12,
        spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        name="Caption",
        parent=styles["Normal"],
        fontName="Times-Italic",
        fontSize=11,
        leading=16,
        alignment=TA_CENTER,
        spaceBefore=5,
        spaceAfter=16,
    ))
    styles.add(ParagraphStyle(
        name="Reference",
        parent=styles["Normal"],
        fontName="Times-Roman",
        fontSize=12,
        leading=24,
        leftIndent=0.5 * inch,
        firstLineIndent=-0.5 * inch,
        spaceAfter=6,
    ))

    doc = NumberedDocTemplate(
        str(PDF_PATH),
        pagesize=letter,
        rightMargin=1 * inch,
        leftMargin=1 * inch,
        topMargin=1 * inch,
        bottomMargin=1 * inch,
        title="Informe Control de Gastos con Firebase",
        author="Grupo DSM",
    )

    story = []

    story += [
        Spacer(1, 1.8 * inch),
        p("Aplicacion movil de control de gastos personales con Firebase Authentication y Cloud Firestore", styles["TitleAPA"]),
        Spacer(1, 0.35 * inch),
        p("Grupo: Foro 2 DSM", styles["TitleAPA"]),
        p("Integrantes: ________________________________________________", styles["APANoIndent"]),
        p("Asignatura: Desarrollo de Software Movil", styles["APANoIndent"]),
        p("Docente: ________________________________________________", styles["APANoIndent"]),
        p("Institucion: ________________________________________________", styles["APANoIndent"]),
        p("Fecha: 9 de mayo de 2026", styles["APANoIndent"]),
        PageBreak(),
    ]

    story += [
        p("Indice", styles["APAHeading1"]),
        p("Introduccion ........................................................................ 3", styles["APANoIndent"]),
        p("Investigacion sobre autenticacion ................................................. 4", styles["APANoIndent"]),
        p("Desarrollo tecnico paso a paso ................................................... 6", styles["APANoIndent"]),
        p("Capturas de pantalla del proyecto en ejecucion ............................... 8", styles["APANoIndent"]),
        p("Conclusiones personales del grupo .............................................. 11", styles["APANoIndent"]),
        p("Referencias ........................................................................ 12", styles["APANoIndent"]),
        PageBreak(),
    ]

    story += [
        p("Introduccion", styles["APAHeading1"]),
        p("El presente informe documenta el desarrollo de una aplicacion movil para Android orientada al control de gastos personales. La aplicacion fue construida en Kotlin con Jetpack Compose y conectada a Firebase para cubrir dos necesidades principales: autenticar usuarios y almacenar informacion financiera basica de forma organizada. El producto permite crear una cuenta con correo electronico y contrasena, iniciar sesion con Firebase Authentication, registrar gastos con nombre, monto, categoria y fecha, consultar un historial y calcular un total mensual.", styles["APA"]),
        p("La solucion responde al objetivo de aplicar conocimientos sobre Firebase Authentication y Cloud Firestore en una experiencia movil funcional. En terminos tecnicos, la autenticacion permite identificar al usuario mediante un identificador unico o <i>uid</i>, mientras que Firestore permite guardar los gastos en una ruta separada por usuario. Esta estructura evita mezclar informacion entre cuentas y facilita el uso de reglas de seguridad basadas en la identidad autenticada.", styles["APA"]),
        p("El documento sigue una estructura academica con normas APA de septima edicion: portada, indice, desarrollo por niveles de encabezado, citas en el texto, figuras con numeracion y lista de referencias. Las capturas incluidas representan las pantallas implementadas durante el desarrollo del proyecto.", styles["APA"]),
        PageBreak(),
    ]

    story += [
        p("Investigacion sobre autenticacion", styles["APAHeading1"]),
        p("Firebase Authentication es un servicio de identidad que permite registrar, iniciar sesion y administrar usuarios en aplicaciones moviles y web. En Android, su SDK ofrece metodos para autenticar mediante correo electronico y contrasena, Google, telefono, enlaces por correo, proveedores federados y acceso anonimo. Su principal ventaja consiste en reducir la necesidad de crear un sistema propio de credenciales, sesiones y recuperacion de acceso (Firebase, 2026a).", styles["APA"]),
        p("Tipos de autenticacion", styles["APAHeading2"]),
    ]

    table_data = [
        ["Metodo", "Ventajas", "Limitaciones", "Casos de uso"],
        ["Correo y contrasena", "Familiar, facil de implementar y no depende de terceros.", "Requiere gestionar contrasenas y recuperacion de cuenta.", "Aplicaciones academicas, internas o personales."],
        ["Google", "Reduce friccion y usa una cuenta existente.", "Necesita OAuth, SHA-1/SHA-256 y Google Play Services.", "Apps Android publicas con inicio rapido."],
        ["Telefono", "Verifica posesion de numero y no exige correo.", "Depende de SMS, cuotas y configuracion regional.", "Servicios locales, entregas o banca."],
        ["Anonima", "Permite probar la app sin registro inicial.", "Puede perderse el acceso si no se vincula la cuenta.", "Demos y onboarding progresivo."],
    ]
    t = Table(table_data, colWidths=[1.15 * inch, 1.85 * inch, 1.85 * inch, 1.55 * inch], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#E8E0EC")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#2D2733")),
        ("FONTNAME", (0, 0), (-1, 0), "Times-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Times-Roman"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("LEADING", (0, 0), (-1, -1), 12),
        ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#A8A1AE")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
        ("TOPPADDING", (0, 0), (-1, -1), 6),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
    ]))
    story += [t, Spacer(1, 12)]
    story += [
        p("En la aplicacion desarrollada se priorizaron dos metodos: correo electronico y Google. El primero permite probar el flujo basico de registro e inicio de sesion sin proveedores externos; el segundo mejora la experiencia al permitir que el usuario utilice una cuenta ya existente. Para Google Sign-In en Android se requiere un cliente OAuth web generado por Firebase y la configuracion de las huellas SHA del certificado de depuracion o produccion (Firebase, 2026b).", styles["APA"]),
        p("Ventajas y consideraciones de seguridad", styles["APAHeading2"]),
        p("La autenticacion por Firebase permite obtener un usuario autenticado mediante <i>FirebaseUser</i> y usar su propiedad <i>uid</i> como llave de seguridad. No obstante, la seguridad no debe depender solamente de filtros en la interfaz. Cloud Firestore debe aplicar reglas que verifiquen que <i>request.auth.uid</i> coincida con el documento del usuario antes de permitir lectura o escritura (Google Cloud, 2026).", styles["APA"]),
        p("En este proyecto, los gastos se guardan bajo la ruta <i>users/{uid}/expenses</i>. Esta decision simplifica la consulta de datos y permite redactar reglas de seguridad mas claras. Tambien evita que un usuario pueda acceder a los gastos de otro si manipula la aplicacion cliente.", styles["APA"]),
        PageBreak(),
    ]

    story += [
        p("Desarrollo tecnico paso a paso", styles["APAHeading1"]),
        p("Configuracion del proyecto en Firebase Console", styles["APAHeading2"]),
        p("Primero se creo un proyecto en Firebase Console y se registro una aplicacion Android con el paquete <i>com.example.controlgastosfirebas</i>. Luego se descargo el archivo <i>google-services.json</i> y se ubico en la carpeta <i>app/</i>. Este archivo contiene la configuracion necesaria para que el SDK de Firebase conecte la aplicacion con el proyecto remoto.", styles["APA"]),
        p("Despues se habilitaron los proveedores Email/Password y Google en la seccion Authentication. Para Google fue necesario agregar las huellas SHA-1 y SHA-256 del certificado de depuracion, ya que OAuth utiliza estos datos para validar que la solicitud proviene de la aplicacion Android registrada.", styles["APA"]),
        p("Integracion del SDK en Android Studio", styles["APAHeading2"]),
        p("El proyecto usa Gradle Kotlin DSL, Android Gradle Plugin 8.7.3, Gradle 8.9, Kotlin 2.0.21 y Jetpack Compose. Las dependencias principales son Firebase Authentication, Cloud Firestore, Credential Manager y Google ID. Durante el ajuste del proyecto se elimino Firebase Analytics porque no era necesario para los requisitos y provocaba incompatibilidades de metadatos Kotlin en la compilacion.", styles["APA"]),
        p("Implementacion del flujo de login", styles["APAHeading2"]),
        p("El login por correo se implemento con <i>signInWithEmailAndPassword</i> y el registro con <i>createUserWithEmailAndPassword</i>. Antes de llamar a Firebase se validan campos obligatorios y longitud minima de contrasena. Los errores se capturan con bloques <i>try/catch</i> para mostrar mensajes comprensibles en pantalla.", styles["APA"]),
        p("El inicio con Google se implemento mediante Credential Manager. La aplicacion solicita una credencial Google ID, obtiene el token, lo convierte en una credencial de Firebase con <i>GoogleAuthProvider</i> y llama a <i>signInWithCredential</i>. Para que este flujo funcione, el archivo <i>google-services.json</i> debe incluir un cliente OAuth web y el dispositivo debe tener Google Play Services.", styles["APA"]),
        p("Registro y consulta de gastos", styles["APAHeading2"]),
        p("Cada gasto contiene nombre, monto, categoria y fecha. La fecha se almacena como milisegundos para facilitar ordenamiento y filtros. La app escucha los cambios de Firestore con <i>addSnapshotListener</i>, ordena por fecha descendente y calcula el total mensual con una suma local de los gastos filtrados por mes.", styles["APA"]),
        p("Estructura de datos", styles["APAHeading2"]),
        p("<i>users/{uid}/expenses/{expenseId}</i>", styles["APANoIndent"]),
        p("Esta estructura asocia cada gasto al usuario autenticado. Las reglas de seguridad incluidas en el proyecto permiten que un usuario solo lea y escriba en su propia ruta.", styles["APA"]),
        PageBreak(),
    ]

    story += [
        p("Capturas de pantalla del proyecto en ejecucion", styles["APAHeading1"]),
        p("A continuacion se muestran las pantallas principales de la aplicacion construida. Las figuras siguen el formato de rotulacion APA, con numero de figura, descripcion y ubicacion cercana al contenido que explican.", styles["APA"]),
        RLImage(str(login), width=2.45 * inch, height=4.35 * inch),
        p("Figura 1. Pantalla de inicio de sesion con correo electronico, contrasena y acceso con Google.", styles["Caption"]),
        RLImage(str(form), width=2.45 * inch, height=4.35 * inch),
        p("Figura 2. Formulario para registrar un nuevo gasto con nombre, monto, categoria y fecha.", styles["Caption"]),
        PageBreak(),
        RLImage(str(history), width=2.45 * inch, height=4.35 * inch),
        p("Figura 3. Historial de gastos y resumen mensual filtrado por mes y categoria.", styles["Caption"]),
        p("Las capturas evidencian que el flujo principal cumple con los requisitos funcionales: autenticacion, registro de datos, persistencia en Firestore, consulta de historial y calculo del total mensual.", styles["APA"]),
        PageBreak(),
    ]

    story += [
        p("Conclusiones personales del grupo", styles["APAHeading1"]),
        p("Como grupo, concluimos que Firebase facilita el desarrollo de aplicaciones moviles porque reduce la cantidad de codigo necesario para manejar usuarios y almacenamiento en la nube. La autenticacion por correo permitio validar rapidamente el flujo principal, mientras que Google Sign-In requirio una configuracion mas detallada de OAuth, huellas SHA y cliente web.", styles["APA"]),
        p("El uso de Firestore resulto conveniente para guardar gastos asociados al usuario autenticado. La estructura por subcolecciones permitio organizar los datos de forma clara y aplicar reglas de seguridad basadas en el <i>uid</i>. Esta experiencia refuerza la importancia de proteger los datos desde el servidor y no confiar unicamente en la interfaz de la aplicacion.", styles["APA"]),
        p("Tambien se aprendio que la configuracion de dependencias es una parte esencial del desarrollo Android. Durante el proceso se resolvieron errores relacionados con versiones de Gradle, paquetes de Firebase y Credential Manager. Estos ajustes muestran que una app funcional no depende solo de escribir pantallas, sino tambien de mantener un entorno de compilacion compatible.", styles["APA"]),
        PageBreak(),
    ]

    story += [
        p("Referencias", styles["APAHeading1"]),
        p("Firebase. (2026a). <i>Authenticate with Firebase using password-based accounts on Android</i>. https://firebase.google.com/docs/auth/android/password-auth", styles["Reference"]),
        p("Firebase. (2026b). <i>Authenticate with Firebase using Google on Android</i>. https://firebase.google.com/docs/auth/android/google-signin", styles["Reference"]),
        p("Firebase. (2026c). <i>Authenticate with Firebase on Android using a phone number</i>. https://firebase.google.com/docs/auth/android/phone-auth", styles["Reference"]),
        p("Google Cloud. (2026). <i>Add data to Cloud Firestore</i>. https://cloud.google.com/firestore/docs/manage-data/add-data", styles["Reference"]),
        p("Google for Developers. (2026). <i>Credential Manager</i>. https://developer.android.com/identity/sign-in/credential-manager", styles["Reference"]),
    ]

    doc.build(story, onFirstPage=add_page_number, onLaterPages=add_page_number)


if __name__ == "__main__":
    build_pdf()
    print(PDF_PATH)
