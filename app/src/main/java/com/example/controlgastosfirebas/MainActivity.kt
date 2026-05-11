package com.example.controlgastosfirebas

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.material3.Button
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.material3.TopAppBar
import androidx.compose.runtime.Composable
import androidx.compose.runtime.DisposableEffect
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.input.PasswordVisualTransformation
import androidx.compose.ui.unit.dp
import androidx.credentials.ClearCredentialStateRequest
import androidx.credentials.CredentialManager
import androidx.credentials.CustomCredential
import androidx.credentials.GetCredentialRequest
import com.google.android.libraries.identity.googleid.GetGoogleIdOption
import com.google.android.libraries.identity.googleid.GoogleIdTokenCredential
import com.google.firebase.Firebase
import com.google.firebase.auth.FirebaseAuth
import com.google.firebase.auth.FirebaseUser
import com.google.firebase.auth.GoogleAuthProvider
import com.google.firebase.auth.auth
import com.google.firebase.firestore.FirebaseFirestore
import com.google.firebase.firestore.Query
import com.google.firebase.firestore.firestore
import kotlinx.coroutines.launch
import kotlinx.coroutines.tasks.await
import java.text.NumberFormat
import java.text.SimpleDateFormat
import java.util.Calendar
import java.util.Date
import java.util.Locale

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        setContent {
            ControlGastosApp()
        }
    }
}

data class Expense(
    val id: String = "",
    val name: String = "",
    val amount: Double = 0.0,
    val category: String = "",
    val dateMillis: Long = 0L
)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun ControlGastosApp(
    auth: FirebaseAuth = Firebase.auth,
    db: FirebaseFirestore = Firebase.firestore
) {
    var user by remember { mutableStateOf(auth.currentUser) }
    var message by remember { mutableStateOf("") }

    DisposableEffect(Unit) {
        val listener = FirebaseAuth.AuthStateListener { user = it.currentUser }
        auth.addAuthStateListener(listener)
        onDispose { auth.removeAuthStateListener(listener) }
    }

    MaterialTheme {
        Surface(modifier = Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
            Scaffold(
                topBar = {
                    TopAppBar(
                        title = { Text("Control de Gastos") },
                        actions = {
                            if (user != null) {
                                TextButton(onClick = {
                                    auth.signOut()
                                    message = "Sesion cerrada."
                                }) {
                                    Text("Salir")
                                }
                            }
                        }
                    )
                }
            ) { padding ->
                Column(
                    modifier = Modifier
                        .padding(padding)
                        .padding(16.dp)
                        .fillMaxSize(),
                    verticalArrangement = Arrangement.spacedBy(12.dp)
                ) {
                    if (message.isNotBlank()) {
                        Text(message, color = MaterialTheme.colorScheme.primary)
                    }

                    if (user == null) {
                        LoginScreen(
                            auth = auth,
                            onMessage = { message = it }
                        )
                    } else {
                        ExpensesScreen(
                            user = user!!,
                            db = db,
                            onMessage = { message = it }
                        )
                    }
                }
            }
        }
    }
}

@Composable
fun LoginScreen(
    auth: FirebaseAuth,
    onMessage: (String) -> Unit
) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var email by remember { mutableStateOf("") }
    var password by remember { mutableStateOf("") }
    var loading by remember { mutableStateOf(false) }

    Card(
        modifier = Modifier.fillMaxWidth(),
        colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.surfaceVariant)
    ) {
        Column(
            modifier = Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(12.dp)
        ) {
            Text("Iniciar sesion", style = MaterialTheme.typography.headlineSmall, fontWeight = FontWeight.Bold)
            OutlinedTextField(
                value = email,
                onValueChange = { email = it.trim() },
                label = { Text("Correo electronico") },
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Email),
                modifier = Modifier.fillMaxWidth()
            )
            OutlinedTextField(
                value = password,
                onValueChange = { password = it },
                label = { Text("Contrasena") },
                visualTransformation = PasswordVisualTransformation(),
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Password),
                modifier = Modifier.fillMaxWidth()
            )
            Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(
                    enabled = !loading,
                    onClick = {
                        scope.launch {
                            loading = true
                            onMessage(signInWithEmail(auth, email, password))
                            loading = false
                        }
                    }
                ) {
                    Text("Entrar")
                }
                OutlinedButton(
                    enabled = !loading,
                    onClick = {
                        scope.launch {
                            loading = true
                            onMessage(registerWithEmail(auth, email, password))
                            loading = false
                        }
                    }
                ) {
                    Text("Crear cuenta")
                }
            }
            OutlinedButton(
                modifier = Modifier.fillMaxWidth(),
                enabled = !loading,
                onClick = {
                    scope.launch {
                        loading = true
                        onMessage(signInWithGoogle(context, auth))
                        loading = false
                    }
                }
            ) {
                Text("Continuar con Google")
            }
        }
    }
}

@Composable
fun ExpensesScreen(
    user: FirebaseUser,
    db: FirebaseFirestore,
    onMessage: (String) -> Unit
) {
    val scope = rememberCoroutineScope()
    val currency = remember { NumberFormat.getCurrencyInstance(Locale("es", "SV")) }
    val currentMonth = remember { monthKey(System.currentTimeMillis()) }
    var selectedMonth by remember { mutableStateOf(currentMonth) }
    var categoryFilter by remember { mutableStateOf("") }
    var expenses by remember { mutableStateOf<List<Expense>>(emptyList()) }

    DisposableEffect(user.uid) {
        val registration = db.collection("users")
            .document(user.uid)
            .collection("expenses")
            .orderBy("dateMillis", Query.Direction.DESCENDING)
            .addSnapshotListener { snapshot, error ->
                if (error != null) {
                    onMessage("Error al cargar gastos: ${error.localizedMessage}")
                    return@addSnapshotListener
                }
                expenses = snapshot?.documents.orEmpty().mapNotNull { document ->
                    val name = document.getString("name").orEmpty()
                    val category = document.getString("category").orEmpty()
                    val amount = document.getDouble("amount") ?: return@mapNotNull null
                    val dateMillis = document.getLong("dateMillis") ?: return@mapNotNull null
                    Expense(document.id, name, amount, category, dateMillis)
                }
            }
        onDispose { registration.remove() }
    }

    val visibleExpenses = expenses.filter { expense ->
        monthKey(expense.dateMillis) == selectedMonth &&
            (categoryFilter.isBlank() || expense.category.contains(categoryFilter, ignoreCase = true))
    }
    val monthlyTotal = visibleExpenses.sumOf { it.amount }

    LazyColumn(verticalArrangement = Arrangement.spacedBy(12.dp)) {
        item {
            Text("Hola, ${user.email ?: "usuario"}", style = MaterialTheme.typography.titleMedium)
        }
        item {
            ExpenseForm(
                selectedMonth = selectedMonth,
                onSave = { expense ->
                    scope.launch {
                        onMessage(saveExpense(db, user.uid, expense))
                    }
                }
            )
        }
        item {
            Card(
                modifier = Modifier.fillMaxWidth(),
                colors = CardDefaults.cardColors(containerColor = MaterialTheme.colorScheme.primaryContainer)
            ) {
                Column(modifier = Modifier.padding(16.dp), verticalArrangement = Arrangement.spacedBy(8.dp)) {
                    Text("Resumen mensual", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
                    OutlinedTextField(
                        value = selectedMonth,
                        onValueChange = { selectedMonth = it.take(7) },
                        label = { Text("Mes YYYY-MM") },
                        modifier = Modifier.fillMaxWidth()
                    )
                    OutlinedTextField(
                        value = categoryFilter,
                        onValueChange = { categoryFilter = it },
                        label = { Text("Filtrar categoria") },
                        modifier = Modifier.fillMaxWidth()
                    )
                    Text("Total: ${currency.format(monthlyTotal)}", style = MaterialTheme.typography.headlineSmall)
                }
            }
        }
        item {
            Text("Historial", style = MaterialTheme.typography.titleLarge, fontWeight = FontWeight.Bold)
        }
        if (visibleExpenses.isEmpty()) {
            item {
                Text("No hay gastos para este filtro.")
            }
        } else {
            items(visibleExpenses, key = { it.id }) { expense ->
                ExpenseItem(expense = expense, currency = currency)
            }
        }
    }
}

@Composable
fun ExpenseForm(
    selectedMonth: String,
    onSave: (Expense) -> Unit
) {
    var name by remember { mutableStateOf("") }
    var amount by remember { mutableStateOf("") }
    var category by remember { mutableStateOf("") }
    var date by remember { mutableStateOf(todayText()) }
    var validation by remember { mutableStateOf("") }

    LaunchedEffect(selectedMonth) {
        if (!date.startsWith(selectedMonth)) {
            date = "$selectedMonth-01"
        }
    }

    Card(modifier = Modifier.fillMaxWidth()) {
        Column(
            modifier = Modifier.padding(16.dp),
            verticalArrangement = Arrangement.spacedBy(10.dp)
        ) {
            Text("Nuevo gasto", style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
            OutlinedTextField(
                value = name,
                onValueChange = { name = it },
                label = { Text("Nombre del gasto") },
                modifier = Modifier.fillMaxWidth()
            )
            OutlinedTextField(
                value = amount,
                onValueChange = { amount = it },
                label = { Text("Monto") },
                keyboardOptions = KeyboardOptions(keyboardType = KeyboardType.Decimal),
                modifier = Modifier.fillMaxWidth()
            )
            OutlinedTextField(
                value = category,
                onValueChange = { category = it },
                label = { Text("Categoria") },
                modifier = Modifier.fillMaxWidth()
            )
            OutlinedTextField(
                value = date,
                onValueChange = { date = it.take(10) },
                label = { Text("Fecha YYYY-MM-DD") },
                modifier = Modifier.fillMaxWidth()
            )
            if (validation.isNotBlank()) {
                Text(validation, color = MaterialTheme.colorScheme.error)
            }
            Button(
                modifier = Modifier.fillMaxWidth(),
                onClick = {
                    val parsedAmount = amount.toDoubleOrNull()
                    val parsedDate = parseDateMillis(date)
                    validation = when {
                        name.isBlank() -> "Ingresa el nombre del gasto."
                        parsedAmount == null || parsedAmount <= 0.0 -> "Ingresa un monto valido mayor que cero."
                        category.isBlank() -> "Ingresa una categoria."
                        parsedDate == null -> "Usa una fecha valida con formato YYYY-MM-DD."
                        else -> ""
                    }
                    if (validation.isBlank()) {
                        onSave(
                            Expense(
                                name = name.trim(),
                                amount = parsedAmount!!,
                                category = category.trim(),
                                dateMillis = parsedDate!!
                            )
                        )
                        name = ""
                        amount = ""
                        category = ""
                    }
                }
            ) {
                Text("Guardar gasto")
            }
        }
    }
}

@Composable
fun ExpenseItem(expense: Expense, currency: NumberFormat) {
    Card(modifier = Modifier.fillMaxWidth()) {
        Column(modifier = Modifier.padding(14.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Text(expense.name, fontWeight = FontWeight.Bold)
                Text(currency.format(expense.amount), fontWeight = FontWeight.Bold)
            }
            HorizontalDivider()
            Row(modifier = Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween) {
                Text(expense.category)
                Text(formatDate(expense.dateMillis))
            }
        }
    }
}

suspend fun signInWithEmail(auth: FirebaseAuth, email: String, password: String): String {
    if (email.isBlank() || password.isBlank()) return "Correo y contrasena son obligatorios."
    if (password.length < 6) return "La contrasena debe tener al menos 6 caracteres."
    return try {
        auth.signInWithEmailAndPassword(email, password).await()
        "Inicio de sesion correcto."
    } catch (error: Exception) {
        "No se pudo iniciar sesion: ${error.localizedMessage}"
    }
}

suspend fun registerWithEmail(auth: FirebaseAuth, email: String, password: String): String {
    if (email.isBlank() || password.isBlank()) return "Correo y contrasena son obligatorios."
    if (password.length < 6) return "La contrasena debe tener al menos 6 caracteres."
    return try {
        auth.createUserWithEmailAndPassword(email, password).await()
        "Cuenta creada correctamente."
    } catch (error: Exception) {
        "No se pudo crear la cuenta: ${error.localizedMessage}"
    }
}

suspend fun signInWithGoogle(context: android.content.Context, auth: FirebaseAuth): String {
    return try {
        val credentialManager = CredentialManager.create(context)
        val webClientId = context.resources.getIdentifier(
            "default_web_client_id",
            "string",
            context.packageName
        )
        if (webClientId == 0) {
            return "Falta google-services.json con el cliente web de Firebase."
        }
        val googleIdOption = GetGoogleIdOption.Builder()
            .setFilterByAuthorizedAccounts(false)
            .setServerClientId(context.getString(webClientId))
            .build()
        val request = GetCredentialRequest.Builder()
            .addCredentialOption(googleIdOption)
            .build()
        val result = credentialManager.getCredential(context, request)
        val credential = result.credential

        if (credential is CustomCredential &&
            credential.type == GoogleIdTokenCredential.TYPE_GOOGLE_ID_TOKEN_CREDENTIAL
        ) {
            val googleCredential = GoogleIdTokenCredential.createFrom(credential.data)
            val firebaseCredential = GoogleAuthProvider.getCredential(googleCredential.idToken, null)
            auth.signInWithCredential(firebaseCredential).await()
            "Inicio de sesion con Google correcto."
        } else {
            "La credencial recibida no corresponde a Google."
        }
    } catch (error: Exception) {
        val detail = error.localizedMessage.orEmpty()
        if (detail.contains("provider dependencies", ignoreCase = true)) {
            "No se encontro el proveedor de Google en este dispositivo. Usa un emulador con imagen Google Play, actualiza Google Play Services o prueba en un telefono Android con Google Play."
        } else {
            "No se pudo iniciar con Google: ${error.localizedMessage}"
        }
    }
}

suspend fun clearGoogleCredentialState(context: android.content.Context) {
    CredentialManager.create(context).clearCredentialState(ClearCredentialStateRequest())
}

suspend fun saveExpense(db: FirebaseFirestore, uid: String, expense: Expense): String {
    return try {
        val data = hashMapOf(
            "name" to expense.name,
            "amount" to expense.amount,
            "category" to expense.category,
            "dateMillis" to expense.dateMillis,
            "createdAt" to System.currentTimeMillis()
        )
        db.collection("users")
            .document(uid)
            .collection("expenses")
            .add(data)
            .await()
        "Gasto guardado."
    } catch (error: Exception) {
        "No se pudo guardar el gasto: ${error.localizedMessage}"
    }
}

fun parseDateMillis(value: String): Long? {
    return try {
        SimpleDateFormat("yyyy-MM-dd", Locale.US).apply { isLenient = false }.parse(value)?.time
    } catch (_: Exception) {
        null
    }
}

fun todayText(): String = SimpleDateFormat("yyyy-MM-dd", Locale.US).format(Date())

fun formatDate(millis: Long): String = SimpleDateFormat("yyyy-MM-dd", Locale.US).format(Date(millis))

fun monthKey(millis: Long): String {
    val calendar = Calendar.getInstance()
    calendar.timeInMillis = millis
    val year = calendar.get(Calendar.YEAR)
    val month = calendar.get(Calendar.MONTH) + 1
    return "%04d-%02d".format(year, month)
}
