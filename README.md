# Control de Gastos con Firebase

Aplicacion Android desarrollada en Kotlin con Jetpack Compose. Permite iniciar sesion con Firebase Authentication, registrar gastos personales, guardarlos en Cloud Firestore por usuario y visualizar un resumen mensual con historial.

## Funcionalidades

- Registro e inicio de sesion con correo electronico y contrasena.
- Inicio de sesion con Google mediante Credential Manager.
- Registro de gastos con nombre, monto, categoria y fecha.
- Persistencia en Firestore bajo `users/{uid}/expenses`.
- Historial de gastos ordenado por fecha.
- Total mensual y filtro opcional por categoria.

## Configuracion rapida

1. Abre el proyecto en Android Studio.
2. Crea un proyecto en [Firebase Console](https://console.firebase.google.com/).
3. Agrega una app Android con el paquete `com.example.controlgastosfirebas`.
4. Descarga `google-services.json` y colocalo en `app/google-services.json`.
5. En Firebase Authentication, habilita `Email/Password` y `Google`.
6. En Firestore, crea una base de datos y publica las reglas de `firestore.rules`.
7. Sincroniza Gradle y ejecuta la app.

## Estructura Firestore

```text
users
  {uid}
    expenses
      {expenseId}
        name: "Almuerzo"
        amount: 5.75
        category: "Comida"
        dateMillis: 1767225600000
        createdAt: 1767225600000
```

## Archivos importantes

- `app/src/main/java/com/example/controlgastosfirebas/MainActivity.kt`: UI, autenticacion y acceso a Firestore.
- `DOCUMENTACION.md`: investigacion tecnica y pasos de implementacion.
- - `informe_control_gastos_firebase_dsm`: Documento entregable en formato ap.
- `firestore.rules`: reglas de seguridad sugeridas.

## Nota

El proyecto se puede abrir sin `google-services.json`, pero Firebase y Google Sign-In solo funcionaran cuando se agregue el archivo real generado por Firebase Console.
