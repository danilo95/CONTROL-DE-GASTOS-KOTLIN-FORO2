# Documentacion Tecnica: Autenticacion Firebase y Control de Gastos

## 1. Investigacion sobre Firebase Authentication

Firebase Authentication es un servicio de identidad que permite registrar, iniciar sesion y administrar usuarios en aplicaciones moviles y web. En Android se integra con el SDK de Firebase y expone metodos para autenticar usuarios mediante proveedores como correo/contrasena, Google, telefono, enlaces por correo y otros proveedores federados.

Fuentes oficiales consultadas:

- [Firebase Auth con correo y contrasena en Android](https://firebase.google.com/docs/auth/android/password-auth)
- [Firebase Auth con Google en Android](https://firebase.google.com/docs/auth/android/google-signin)
- [Firebase Auth con telefono en Android](https://firebase.google.com/docs/auth/android/phone-auth)
- [Agregar datos en Cloud Firestore](https://cloud.google.com/firestore/docs/manage-data/add-data)

### Tipos de autenticacion

| Tipo | Ventajas | Limitaciones | Casos de uso |
| --- | --- | --- | --- |
| Correo y contrasena | Facil de implementar, familiar para usuarios, no depende de cuentas externas. | Requiere recuperar contrasenas, validar entradas y protegerse contra cuentas falsas. | Apps academicas, sistemas internos, apps personales. |
| Google | Flujo rapido, menor friccion, aprovecha una cuenta existente del usuario. | Requiere configurar SHA y cliente OAuth; depende de servicios de Google Play. | Apps Android publicas, apps que buscan login rapido. |
| Telefono | Util para usuarios sin correo frecuente; verifica posesion del numero. | Costos/cuotas, dependencia de SMS, requiere consentimiento porque el numero se envia y almacena para prevencion de abuso. | Apps de delivery, banca, comercio local. |
| Enlace por correo | No requiere recordar contrasena. | Requiere configuracion de enlaces profundos y dominios autorizados. | Apps con login ocasional o experiencia passwordless. |
| Proveedores federados | Permite usar identidades externas como Microsoft, Apple o GitHub. | Cada proveedor exige configuracion adicional. | Apps empresariales o multiplataforma. |
| Anonima | Permite probar la app sin registro inicial. | Si no se vincula con una cuenta, el usuario puede perder acceso al cambiar dispositivo. | Demos, carritos temporales, onboarding progresivo. |

### Esquema general de autenticacion

```mermaid
flowchart LR
    A["Usuario"] --> B["Pantalla Login"]
    B --> C{"Proveedor"}
    C --> D["Correo/Contrasena"]
    C --> E["Google"]
    D --> F["Firebase Authentication"]
    E --> G["Credential Manager"]
    G --> F
    F --> H["FirebaseUser uid"]
    H --> I["Reglas de Firestore"]
    I --> J["users/{uid}/expenses"]
```

### Ventajas de Firebase Authentication

Firebase Authentication reduce el trabajo necesario para gestionar identidad, sesiones y proveedores externos. En lugar de construir una solucion propia de credenciales, la aplicacion delega el registro, inicio de sesion y mantenimiento de sesion a Firebase. Esto tambien facilita el uso del `uid` del usuario autenticado en Firestore Security Rules.

### Limitaciones y cuidados

Una app que usa Firebase debe configurar correctamente sus metodos de acceso en Firebase Console. Para Google Sign-In en Android tambien es necesario registrar la huella SHA del certificado de depuracion o produccion. Ademas, la seguridad real de los datos no debe depender solo de filtros en la app: Firestore necesita reglas que comparen `request.auth.uid` con el documento del usuario.

## 2. Implementacion de Autenticacion en la Aplicacion

### 2.1 Configuracion del proyecto en Firebase Console

1. Se crea un proyecto en Firebase Console.
2. Se registra una aplicacion Android con el paquete:

```text
com.example.controlgastosfirebas
```

3. Se descarga el archivo `google-services.json`.
4. Se coloca el archivo en:

```text
app/google-services.json
```

5. En Authentication > Sign-in method se habilitan:

- Email/Password
- Google

6. Para Google se agrega la huella SHA-1 del proyecto Android. En desarrollo puede obtenerse desde Android Studio o con Gradle en la tarea `signingReport`.

### 2.2 Integracion del SDK en Android Studio

El proyecto usa Gradle con catalogo de versiones en `gradle/libs.versions.toml`. Las dependencias principales son:

```kotlin
implementation(platform("com.google.firebase:firebase-bom:34.7.0"))
implementation("com.google.firebase:firebase-auth")
implementation("com.google.firebase:firebase-firestore")
implementation("androidx.credentials:credentials:1.3.0")
implementation("androidx.credentials:credentials-play-services-auth:1.3.0")
implementation("com.google.android.libraries.identity.googleid:googleid:1.1.1")
```

Firebase recomienda usar Firebase Android BoM para mantener versiones compatibles de sus librerias. Para Google en Android, la documentacion actual indica usar Credential Manager junto con Google ID.

### 2.3 Flujo de login por correo

```mermaid
sequenceDiagram
    participant U as Usuario
    participant A as App Android
    participant F as Firebase Auth
    U->>A: Ingresa correo y contrasena
    A->>A: Valida campos no vacios y longitud minima
    A->>F: signInWithEmailAndPassword(email, password)
    F-->>A: AuthResult o error
    A->>A: Muestra pantalla de gastos o mensaje de error
```

En la app, el login por correo esta implementado con:

```kotlin
auth.signInWithEmailAndPassword(email, password).await()
```

El registro usa:

```kotlin
auth.createUserWithEmailAndPassword(email, password).await()
```

### 2.4 Flujo de login con Google

```mermaid
sequenceDiagram
    participant U as Usuario
    participant A as App Android
    participant C as Credential Manager
    participant G as Google
    participant F as Firebase Auth
    U->>A: Presiona Continuar con Google
    A->>C: Solicita credencial Google ID
    C->>G: Seleccion de cuenta
    G-->>C: ID token
    C-->>A: GoogleIdTokenCredential
    A->>F: signInWithCredential(GoogleAuthProvider)
    F-->>A: Usuario autenticado
```

La app obtiene el cliente web desde el recurso `default_web_client_id`, generado por `google-services.json`, y luego crea una credencial de Firebase:

```kotlin
val firebaseCredential = GoogleAuthProvider.getCredential(googleCredential.idToken, null)
auth.signInWithCredential(firebaseCredential).await()
```

### 2.5 Validaciones y manejo de errores

La aplicacion valida:

- Correo y contrasena obligatorios.
- Contrasena minima de 6 caracteres.
- Nombre de gasto obligatorio.
- Monto numerico mayor que cero.
- Categoria obligatoria.
- Fecha con formato `YYYY-MM-DD`.

Los errores de Firebase se capturan con `try/catch` y se muestran como mensajes en pantalla. Esto evita cierres inesperados y permite orientar al usuario cuando hay credenciales invalidas, mala conexion, configuracion incompleta o permisos insuficientes.

## 3. Desarrollo de la Aplicacion de Control de Gastos

### 3.1 Modelo de gasto

```kotlin
data class Expense(
    val id: String = "",
    val name: String = "",
    val amount: Double = 0.0,
    val category: String = "",
    val dateMillis: Long = 0L
)
```

### 3.2 Guardado en Firestore

Los gastos se almacenan en una subcoleccion por usuario:

```text
users/{uid}/expenses/{expenseId}
```

Esto permite reglas de seguridad simples, porque el documento padre pertenece al usuario autenticado.

```mermaid
erDiagram
    USER ||--o{ EXPENSE : owns
    USER {
        string uid
    }
    EXPENSE {
        string name
        number amount
        string category
        number dateMillis
        number createdAt
    }
```

### 3.3 Historial y resumen mensual

La app escucha los gastos del usuario con `addSnapshotListener`, ordenados por `dateMillis` descendente. Luego filtra localmente por mes usando una clave `YYYY-MM` y suma los montos visibles:

```kotlin
val visibleExpenses = expenses.filter { monthKey(it.dateMillis) == selectedMonth }
val monthlyTotal = visibleExpenses.sumOf { it.amount }
```

El filtro por categoria es opcional y se aplica sobre la lista visible. Esto cubre el requisito adicional de filtrar por categoria o por mes.

## 4. Reglas de seguridad recomendadas

Las reglas se encuentran en `firestore.rules`. La idea principal es:

- Un usuario solo puede leer y escribir dentro de `users/{suUid}`.
- Los gastos creados deben tener campos esperados.
- El monto debe ser numerico y mayor que cero.

```text
allow read, write: if request.auth != null && request.auth.uid == userId;
```

## 5. Conclusiones

Firebase Authentication permite implementar acceso seguro sin desarrollar un sistema propio de identidad. Al combinarlo con Firestore, cada gasto puede asociarse al `uid` del usuario autenticado. La arquitectura usada en esta app es adecuada para una aplicacion academica o prototipo funcional porque separa naturalmente los datos por usuario, reduce la complejidad del backend y mantiene la seguridad en reglas del servidor.
