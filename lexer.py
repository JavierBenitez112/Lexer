import sys

# --- CONFIGURACIÓN DE TOKENS Y PALABRAS RESERVADAS ---
KEYWORDS = {
    'public', 'class', 'private', 'static', 'final', 'double', 'int',
    'String', 'void', 'new', 'if', 'else', 'return', 'this', 'System', 'out', 'println'
}

# --- CLASE PRINCIPAL DEL SCANNER ---
class JavaScanner:
    def __init__(self, source_code):
        self.source = source_code
        self.length = len(source_code)
        self.pos = 0        # Puntero actual en el string global
        self.line = 1       # Contador de líneas
        self.col = 1        # Contador de columnas
        
        # Estructuras de datos solicitadas
        self.tokens = []    # Lista secuencial de tokens
        self.symbol_table = {} # Tabla de símbolos (Diccionario: Lexema -> Info)

    def is_at_end(self):
        return self.pos >= self.length

    def advance(self):
        """Avanza el puntero un carácter y actualiza columna/línea."""
        if self.is_at_end(): return None
        char = self.source[self.pos]
        self.pos += 1
        
        if char == '\n':
            self.line += 1
            self.col = 1
        else:
            self.col += 1
        return char

    def peek(self):
        """Mira el carácter actual sin avanzar (Lookahead de 1)."""
        if self.is_at_end(): return '\0'
        return self.source[self.pos]

    def peek_next(self):
        """Mira el siguiente carácter (Lookahead de 2)."""
        if self.pos + 1 >= self.length: return '\0'
        return self.source[self.pos + 1]

    def add_token(self, tipo, lexema, linea, col_inicio):
        """Registra el token encontrado."""
        self.tokens.append({
            'linea': linea,
            'col': col_inicio,
            'tipo': tipo,
            'lexema': lexema
        })

    def scan_tokens(self):
        """Bucle principal de escaneo."""
        while not self.is_at_end():
            start_col = self.col
            char = self.advance()

            # 1. Manejo de Espacios en Blanco
            if char in [' ', '\r', '\t', '\n']:
                continue

            # 2. Manejo de Operadores y Puntuación (Caracteres simples y compuestos)
            # Paréntesis y delimitadores
            if char == '(': self.add_token('PARENTESIS_A', '(', self.line, start_col)
            elif char == ')': self.add_token('PARENTESIS_C', ')', self.line, start_col)
            elif char == '{': self.add_token('LLAVE_A', '{', self.line, start_col)
            elif char == '}': self.add_token('LLAVE_C', '}', self.line, start_col)
            elif char == '[': self.add_token('CORCHETE_A', '[', self.line, start_col)
            elif char == ']': self.add_token('CORCHETE_C', ']', self.line, start_col)
            elif char == ';': self.add_token('PUNTO_Y_COMA', ';', self.line, start_col)
            elif char == ',': self.add_token('COMA', ',', self.line, start_col)
            elif char == '.': self.add_token('PUNTO', '.', self.line, start_col)
            
            # Operadores con posible segundo carácter (Lookahead)
            elif char == '+':
                if self.peek() == '+': # Detecta ++
                    self.advance()
                    self.add_token('OP_INCREMENTO', '++', self.line, start_col)
                elif self.peek() == '=': # Detecta +=
                    self.advance()
                    self.add_token('OP_ASIGNACION_SUMA', '+=', self.line, start_col)
                else:
                    self.add_token('OP_SUMA', '+', self.line, start_col)
            
            elif char == '-':
                if self.peek() == '=': # Detecta -=
                    self.advance()
                    self.add_token('OP_ASIGNACION_RESTA', '-=', self.line, start_col)
                else:
                    self.add_token('OP_RESTA', '-', self.line, start_col)

            elif char == '*': self.add_token('OP_MULT', '*', self.line, start_col)
            
            elif char == '=':
                if self.peek() == '=': # Detecta ==
                    self.advance()
                    self.add_token('OP_IGUALDAD', '==', self.line, start_col)
                else:
                    self.add_token('OP_ASIGNACION', '=', self.line, start_col)

            elif char == '<':
                if self.peek() == '=': # Detecta <=
                    self.advance()
                    self.add_token('OP_MENOR_IGUAL', '<=', self.line, start_col)
                else:
                    self.add_token('OP_MENOR', '<', self.line, start_col)

            # 3. Manejo de Comentarios y División
            elif char == '/':
                if self.peek() == '/': # Comentario de una línea
                    while self.peek() != '\n' and not self.is_at_end():
                        self.advance()
                elif self.peek() == '*': # Comentario de bloque /* ... */
                    self.advance() # Consumir *
                    while not self.is_at_end():
                        if self.peek() == '*' and self.peek_next() == '/':
                            self.advance(); self.advance() # Consumir */
                            break
                        self.advance()
                else:
                    self.add_token('OP_DIV', '/', self.line, start_col)

            # 4. Manejo de Cadenas (Strings)
            elif char == '"':
                string_val = ""
                while self.peek() != '"' and not self.is_at_end():
                    string_val += self.advance()
                
                if self.is_at_end():
                    print(f"Error Léxico: Cadena no cerrada en línea {self.line}")
                    return # O estrategia de recuperación
                
                self.advance() # Cierra la comilla
                # Guardamos la cadena completa con comillas para el lexema
                self.add_token('CONSTANTE_STRING', f'"{string_val}"', self.line, start_col)

            # 5. Manejo de Números (Enteros y Doubles)
            elif char.isdigit():
                num_str = char
                is_double = False
                while self.peek().isdigit():
                    num_str += self.advance()
                
                # Buscar parte decimal
                if self.peek() == '.' and self.peek_next().isdigit():
                    is_double = True
                    num_str += self.advance() # Consumir el punto
                    while self.peek().isdigit():
                        num_str += self.advance()
                
                tipo = 'CONSTANTE_DOUBLE' if is_double else 'CONSTANTE_INT'
                self.add_token(tipo, num_str, self.line, start_col)

            # 6. Manejo de Identificadores y Palabras Reservadas
            elif char.isalpha() or char == '_': # Java permite _ al inicio
                lexema = char
                while self.peek().isalnum() or self.peek() == '_':
                    lexema += self.advance()
                
                if lexema in KEYWORDS:
                    self.add_token('KEYWORD', lexema, self.line, start_col)
                else:
                    self.add_token('IDENTIFICADOR', lexema, self.line, start_col)
                    # Agregar a Tabla de Símbolos si es nuevo
                    if lexema not in self.symbol_table:
                        self.symbol_table[lexema] = {
                            'id': len(self.symbol_table) + 1,
                            'primera_aparicion': f"Ln {self.line}, Col {start_col}"
                        }
            
            else:
                print(f"Error: Carácter inesperado '{char}' en línea {self.line}")

# --- ENTRADA DEL CÓDIGO JAVA (Copiado del prompt) ---
codigo_java = """
public class PotionBrewer {
    // Ingredient costs in gold coins
    private static final double HERB_PRICE = 5.50;
    private static final int MUSHROOM_PRICE = 3;
    private String brewerName;
    private double goldCoins;
    private int potionsBrewed;

    public PotionBrewer(String name, double startingGold) {
        this.brewerName = name;
        this.goldCoins = startingGold;
        this.potionsBrewed = 0;
    }

    public static void main(String[] args) {
        PotionBrewer wizard = new PotionBrewer("Gandalf, the Wise", 100.0);
        String[] ingredients = {"Mandrake Root", "Dragon Scale", "Phoenix Feather"};

        wizard.brewHealthPotion(3, 2); // 3 herbs, 2 mushrooms
        wizard.brewHealthPotion(5, 4);

        wizard.printStatus();
    }

    /* Brews a potion if we have enough gold */
    public void brewHealthPotion(int herbCount, int mushroomCount) {
        double totalCost = (herbCount * HERB_PRICE) + (mushroomCount * MUSHROOM_PRICE);
        if (totalCost <= this.goldCoins) {
            this.goldCoins -= totalCost; // Deduct the cost
            this.potionsBrewed++;
            System.out.println("Success! Potion brewed for " + totalCost + " gold.");
        } else {
            System.out.println("Not enough gold! Need: " + totalCost);
        }
    }

    // Prints the current brewer status
    public void printStatus() {
        System.out.println("\n=== Brewer Status ===");
        System.out.println("Name: " + this.brewerName);
        System.out.println("Gold remaining: " + this.goldCoins);
        System.out.println("Potions brewed: " + this.potionsBrewed);
    }
}
"""

# --- EJECUCIÓN DEL SCANNER ---
scanner = JavaScanner(codigo_java)
scanner.scan_tokens()

# --- IMPRESIÓN DE RESULTADOS ---

print("=== LISTA DE TOKENS ===")
print(f"{'Línea':<6} | {'Col':<4} | {'Tipo':<20} | {'Lexema'}")
print("-" * 50)
for t in scanner.tokens:
    print(f"{t['linea']:<6} | {t['col']:<4} | {t['tipo']:<20} | {t['lexema']}")

print("\n=== TABLA DE SÍMBOLOS (Identificadores Detectados) ===")
print(f"{'ID':<4} | {'Lexema':<20} | {'Primera Aparición'}")
print("-" * 50)
for lexema, info in scanner.symbol_table.items():
    print(f"{info['id']:<4} | {lexema:<20} | {info['primera_aparicion']}")


# ==============================================================================
# RESPUESTAS A LAS PREGUNTAS TEÓRICAS (COMO COMENTARIOS)
# ==============================================================================

"""
1. EXPLIQUE DETALLADAMENTE CÓMO FUNCIONA SU SCANNER:
   
   Este scanner utiliza un enfoque de "Ad-hoc Scanning" o escaneo manual, sin usar 
   automátas finitos deterministas (DFA) precompilados ni expresiones regulares.
   
   - Puntero y Buffer: Mantenemos un puntero `pos` que recorre el string de entrada 
     carácter por carácter.
   - Lookahead (Previsualización): Usamos `peek()` para ver el carácter actual y 
     `peek_next()` para ver el siguiente sin consumir el puntero. Esto es vital para 
     distinguir entre un operador simple ('+') y uno compuesto ('++' o '+=').
   - Dispatcher (Switch Gigante): El ciclo `while` principal lee un carácter y, 
     basándose en qué es (letra, dígito, símbolo, comilla), deriva el flujo a una 
     lógica específica de acumulación:
       - Si es Letra: Entra en modo "Identificador/Keyword", consumiendo caracteres 
         hasta encontrar un separador. Luego verifica si es palabra reservada.
       - Si es Dígito: Entra en modo "Número", buscando un posible punto decimal.
       - Si es Comilla: Entra en modo "String", consumiendo todo hasta la siguiente comilla.
       - Si es /: Verifica si es división o inicio de comentario.

2. EXPLIQUE QUÉ MODIFICACIONES TENDRÍA QUE HACER PARA IMPLEMENTAR RECUPERACIÓN DE ERRORES:

   Actualmente, el scanner solo imprime errores y en algunos casos se detiene o continúa 
   de forma insegura. Para una recuperación robusta se necesita:

   a) Modo de Pánico (Panic Mode Recovery):
      Si encontramos un carácter ilegal (ej. un símbolo '@' fuera de un string), en lugar 
      de crashear, el scanner debe:
      - Generar un token de tipo `ERROR`.
      - Descartar el carácter inválido.
      - Continuar el bucle para intentar encontrar el siguiente token válido.
   
   b) Sincronización de Strings:
      Si se llega al final de una línea (`\n`) y una cadena (`"`) sigue abierta, el scanner 
      debe forzar el cierre del token STRING y emitir un error, en lugar de comerse 
      todo el código restante pensando que es parte del texto.

3. SI EL CÓDIGO ESTUVIERA EN JAPONÉS (SIN ESPACIOS), ¿QUÉ MODIFICACIONES HARÍA?:

   El japonés no utiliza espacios para separar palabras, lo que rompe la lógica fundamental 
   de `if char == ' ': continue`. Las modificaciones serían drásticas (Segmentation):

   a) Eliminación de delimitadores por espacio: No podemos confiar en espacios para saber 
      dónde termina un identificador y empieza una palabra reservada.
   
   b) Algoritmo "Maximal Munch" (Coincidencia más larga) con Diccionario:
      El scanner necesitaría un diccionario completo de todas las palabras clave y 
      nombres de variables conocidos. Al leer, debe intentar formar la palabra más larga 
      posible que tenga sentido. 
      - Ejemplo: Si lee "intvar", debe decidir si es la keyword `int` y la variable `var` 
        o una variable llamada `intvar`. En lenguajes sin espacios, esto suele requerir 
        backtracking o heurísticas estadísticas.

   c) Codificación de Caracteres:
      El método `advance()` que avanza de 1 en 1 byte/char funcionaría en Python 3 
      (que usa Unicode por defecto), pero en lenguajes como C habría que manejar 
      caracteres multibyte (UTF-8/16) para no cortar un kanji a la mitad.
"""