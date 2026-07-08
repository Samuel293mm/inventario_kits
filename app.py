import sqlite3
from flask import Flask, render_template, request, redirect, session, url_for, jsonify, send_file
from datetime import datetime
import re
import qrcode
import io
from PIL import Image
from pyzbar.pyzbar import decode

app = Flask(__name__)
app.secret_key = 'clave_secreta_inventario_123'

# --- LISTA DE PIEZAS (Ultimate 2.0 y Elegoo) ---
ULTIMATE_PARTS_RAW = """
4x Viga0824-016
5x Viga0824-032
3x Viga0824-064
2x Viga0824-128
1x Viga0824-176
2x Viga0824-192
2x Viga0808-024
2x Placa0324-056
3x Placa0324-088
4x Viga0412-076
4x Viga0412-092
4x Viga0412-140
6x Viga0412-188
2x Viga0412-220
2x Soporte P3
3x Soporte de motor codificador CC de 25 mm
4x Soporte 3x3
2x Placa 3x6
1x Placa 7x9-B
4x Conector para Eje 4mm
4x Refuerzo 1616-08-M
1 Plato Giratorio D34x24mm
1x Placa de Liberación Rápida
2x Soporte de 25mm Motor 72T
2x Soporte Acrílico MegaPi
4x Soporte de Goma
4x Goma 90T B
6x Polea Plástica 90T
3x Engranaje Plástico 8T
2x Engranaje Plástico 56T
2x Engranaje Plástico 72T
1x Soporte para Teléfono Celular 360°
2x Oruga 80x139mm
1x Porta Pila 6AA
12x Buje de Cobre 4x8x4mm
12x Collar de Eje 4mm
8x Eje Roscado 4x39mm
2x Eje-D 4x50mm
2x Eje-D 4x88mm
1x Eje-D 4x160mm
4x Separador de Bronce M4x16
4x Arandela Plástica 4x7x2
4x Arandela Plástica 4x7x3
4x Arandela Plástica 4x7x10
20x Remoche Plástico 4060
20x Remoche Plástico 4100
20x Remoche Plástico 4120
12x Prisionero M3x5
8x Prisionero M3x8
6x Tornillo Fresado M3x8
4x Tornillo Fresado M3x10
50x Tornillo M4x8
46x Tornillo M4x14
10x Tornillo M4x16
4x Tornillo M4x22
4x Tornillo M4x30
47x Tuerca M4
10x Tuerca Autofrenante M4
1x Motor de CC con codificador de 25 mm, 9 V/86 RPM
2x Motor de CC con codificador de 25 mm, 9 V/185 RPM
1x Pinza de Robot
3x Cable de 25 mm para motor codificador de CC
1x MegaPi
4x Controlador de motor de CC/codificador MegaPi
1x Protector de MegaPi para RJ25
1x Módulo Bluetooth
1x Sensor Ultrasonido Me
1x Módulo Sigue Línea Me
1x Módulo Disparador Me
1x Módulo Giroscopio de 3 Ejes con Acelerómetro
1x Módulo Adaptador Me
1x Cable USB-B de 1,3 m
1x Cable 6P6C RJ25-20cm
1x Cable 6P6C RJ25-35cm
10x Banda Elástica
10x Precinto de Nylon 1.9x100
1x Destornillador PH2+HEX2.5mm
1x Llave de Tubo 4 vías
1x Llave de 5 mm y 7 mm
1x Llave Allen 1,5 mm
"""

ELEGOO_PARTS_RAW = """
1x Sensor ultrasónico (HC-SR04)
1x Sensor de temperatura y humedad (DHT11)
1x Sensor de movimiento PIR (HC-SR501)
1x Módulo de sensor de nivel de agua (Sensor de palanca de agua)
1x Módulo de sensor de sonido / micrófono
1x Módulo giroscopio y acelerómetro de 3 ejes (GY-521 / MPU6050)
1x Sensor de receptor infrarrojo (Receptor IR)
1x Sensor de temperatura termistor (NTC)
1x rotary encoder modulo
1x Modulo rtc ds1307
1x Placa de desarrollo ELEGOO Mega 2560 R3
1x Placa de expansión para prototipos (Prototype Extension Shield) con mini protoboard
1x Protoboard grande de 830 puntos (Breadboard)
1x Módulo de fuente de alimentación para protoboard (Power Supply Module)
1x Servomotor (SG90) (con sus hélices y tornillos de plástico)
1x Motor paso a paso de 5V (Motor paso a paso 28BYJ-48) con su tarjeta controladora (ULN2003)
1x Motor DC pequeño de 3V-6V con una hélice de plástico (ventilador)
1x Módulo de Joystick de dos ejes
1x Pantalla LCD 1602 con pinos soldados
1x Módulo de matriz de puntos LED 8x8
1x Pantalla de 7 segmentos de 1 dígito
1x Pantalla de 7 segmentos de 4 dígitos
5x LED Blanco
5x LED Amarillo
5x LED Azul
5x LED Verde
5x LED Rojo
1x LED RGB (Rojo, Verde, Azul)
2x Fotorresistencia (LDR / Sensor de luz)
1x Zumbador activo (Zumbador activo)
1x Zumbador pasivo (Zumbador pasivo)
1x Módulo RFID (RC522) con llavero y tarjeta blanca
1x Módulo de Relé de 1 canal (Relé de 5V)
1x Circuito integrado Registro de Desplazamiento (74HC595)
1x Circuito integrado Controlador de Motor L293D
2x Potenciómetro de 10K Ohmios
5x Pulsadores pequeños (Push Buttons) con capuchones intercambiables
1x interruptor de bola/inclinación (interruptor de inclinación)
5x transistores NPN (PN2222)
5x transistores FET (1N4007)
2x Diodos rectificadores
10x Resistencia de 10Ω
10x Resistencia de 100Ω
10x Resistencia de 220Ω
10x Resistencia de 330Ω
10x Resistencia de 1kΩ
10x Resistencia de 2kΩ
10x Resistencia de 5.1kΩ
10x Resistencia de 10kΩ
10x Resistencia de 100kΩ
10x Resistencia de 1MΩ
5x Condensador electrolítico (10uF 50V)
5x Condensador electrolítico (100uF 50V)
5x Condensador cerámico (22pf)
5x Condensador cerámico (0.1uf)
1x Cable USB para conectar la placa Mega a la computadora
1x Control remoto infrarrojo (IR Remote)
1x Conector de batería de 9V con enchufe DC macho
1x Batería de 9V (en algunos empaques viene incluido)
65x Cables puentes macho a macho rígidos/flexibles (Jumpers)
20x Cables puente hembra a macho (Dupont)
"""

def parse_parts(raw_string):
    parts = []
    for line in raw_string.strip().split('\n'):
        line = line.strip()
        if not line: continue
        match = re.match(r'^(\d+)x\s*(.*)$', line)
        if match:
            qty = int(match.group(1))
            name = match.group(2).strip()
            parts.append((name, qty))
    return parts

def init_db():
    conn = sqlite3.connect('inventario.db')
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password TEXT, display_name TEXT, role TEXT DEFAULT 'user', assigned_kit_id INTEGER)''')
    c.execute('''CREATE TABLE IF NOT EXISTS kits (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, assigned_to_id INTEGER, status TEXT, observations TEXT, last_inventory_date TEXT)''')
    c.execute('''CREATE TABLE IF NOT EXISTS part_master (id INTEGER PRIMARY KEY AUTOINCREMENT, part_name TEXT, expected_qty INTEGER)''')
    c.execute('''CREATE TABLE IF NOT EXISTS kit_part_status (id INTEGER PRIMARY KEY AUTOINCREMENT, kit_id INTEGER, part_id INTEGER, actual_qty INTEGER, FOREIGN KEY(kit_id) REFERENCES kits(id), FOREIGN KEY(part_id) REFERENCES part_master(id))''')

    c.execute('SELECT COUNT(*) FROM kits')
    if c.fetchone()[0] == 0:
        for i in range(1, 5): c.execute("INSERT INTO kits (name, status, observations, last_inventory_date) VALUES (?, ?, ?, ?)", (f"Kit Ultimate 2.0 #{i}", "Sin inventariar", "", datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        for i in range(1, 3): c.execute("INSERT INTO kits (name, status, observations, last_inventory_date) VALUES (?, ?, ?, ?)", (f"Kit ELEGOO Mega 2560 #{i}", "Sin inventariar", "", datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

    c.execute("INSERT OR IGNORE INTO users (username, password, display_name, role, assigned_kit_id) VALUES (?, ?, ?, ?, ?)", ('admin', 'admin', 'Administrador', 'admin', None))
    
    default_users = [
        ('ki1 2.0', '123', 'Kit 1 Ultimate', 'user', 1),
        ('ki2 2.0', '456', 'Kit 2 Ultimate', 'user', 2),
        ('ki3 2.0', '789', 'Kit 3 Ultimate', 'user', 3),
        ('ki4 2.0', '012', 'Kit 4 Ultimate', 'user', 4),
        ('ki1 ELE', '345', 'Kit 1 Elegoo', 'user', 5),
        ('ki2 ELE', '678', 'Kit 2 Elegoo', 'user', 6)
    ]
    for user in default_users:
        c.execute("INSERT OR IGNORE INTO users (username, password, display_name, role, assigned_kit_id) VALUES (?, ?, ?, ?, ?)", user)

    c.execute('SELECT COUNT(*) FROM part_master')
    if c.fetchone()[0] == 0:
        parts_ult = parse_parts(ULTIMATE_PARTS_RAW)
        for part_name, expected_qty in parts_ult:
            c.execute("INSERT INTO part_master (part_name, expected_qty) VALUES (?, ?)", (part_name, expected_qty))
            part_id = c.lastrowid
            for kit_id in range(1, 5): c.execute("INSERT INTO kit_part_status (kit_id, part_id, actual_qty) VALUES (?, ?, ?)", (kit_id, part_id, 0))
        
        parts_ele = parse_parts(ELEGOO_PARTS_RAW)
        for part_name, expected_qty in parts_ele:
            c.execute("INSERT INTO part_master (part_name, expected_qty) VALUES (?, ?)", (part_name, expected_qty))
            part_id = c.lastrowid
            for kit_id in range(5, 7): c.execute("INSERT INTO kit_part_status (kit_id, part_id, actual_qty) VALUES (?, ?, ?)", (kit_id, part_id, 0))

    conn.commit()
    conn.close()

init_db()

def get_db():
    conn = sqlite3.connect('inventario.db')
    conn.row_factory = sqlite3.Row
    return conn

@app.route('/')
def home():
    if 'user' in session: return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password)).fetchone()
        conn.close()
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            session['assigned_kit_id'] = user['assigned_kit_id']
            return redirect(url_for('dashboard'))
        return render_template('login.html', error="Credenciales incorrectas")
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    return redirect(url_for('login'))

@app.route('/scan/<int:kit_id>')
def scan_kit_direct(kit_id):
    conn = get_db()
    # Buscamos al usuario que tiene este kit asignado
    user = conn.execute("SELECT * FROM users WHERE assigned_kit_id = ? AND role = 'user'", (kit_id,)).fetchone()
    conn.close()
    
    if user:
        # INICIO DE SESIÓN AUTOMÁTICO
        session['user_id'] = user['id']
        session['username'] = user['username']
        session['role'] = user['role']
        session['assigned_kit_id'] = user['assigned_kit_id']
        # Lo enviamos directamente a la pantalla de su kit
        return redirect(url_for('manage_kit', kit_id=kit_id))
    else:
        # Si no tiene usuario asignado, que haga el login normal
        return redirect(url_for('login'))

@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect(url_for('login'))
    conn = get_db()
    
    if session['role'] == 'admin':
        kits = conn.execute('''
            SELECT kits.*, users.display_name as assigned_name 
            FROM kits LEFT JOIN users ON kits.assigned_to_id = users.id
        ''').fetchall()
    else:
        kit_id = session['assigned_kit_id']
        kits = conn.execute('''
            SELECT kits.*, users.display_name as assigned_name 
            FROM kits LEFT JOIN users ON kits.assigned_to_id = users.id
            WHERE kits.id = ?
        ''', (kit_id,)).fetchall()
        
    users = conn.execute("SELECT * FROM users WHERE role = 'user'").fetchall()
    conn.close()
    return render_template('dashboard.html', kits=kits, users=users)

@app.route('/kit/<int:kit_id>', methods=['GET', 'POST'])
def manage_kit(kit_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    if session['role'] != 'admin' and session['assigned_kit_id'] != kit_id:
        return redirect(url_for('dashboard'))
        
    conn = get_db()
    kit = conn.execute('SELECT * FROM kits WHERE id = ?', (kit_id,)).fetchone()
    users = conn.execute('SELECT * FROM users WHERE role = "user" ORDER BY display_name').fetchall()
    
    if request.method == 'POST':
        observation = request.form['observations']
        assigned_name = request.form.get('assigned_name', '').strip()
        assigned_to_id = None
        if assigned_name:
            user = conn.execute("SELECT id FROM users WHERE display_name = ?", (assigned_name,)).fetchone()
            if user: assigned_to_id = user['id']
        
        conn.execute('UPDATE kits SET observations = ?, assigned_to_id = ?, last_inventory_date = ? WHERE id = ?', 
                     (observation, assigned_to_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), kit_id))
        conn.commit()
        return redirect(url_for('dashboard'))

    parts_inventory = conn.execute('''
        SELECT pm.id as part_id, pm.part_name, pm.expected_qty, kps.actual_qty
        FROM part_master pm JOIN kit_part_status kps ON pm.id = kps.part_id
        WHERE kps.kit_id = ? ORDER BY pm.id
    ''', (kit_id,)).fetchall()
    conn.close()
    return render_template('kit.html', kit=kit, users=users, parts=parts_inventory)

# --- GENERACIÓN DE CÓDIGO QR ---
@app.route('/qr/<int:kit_id>')
def generate_qr(kit_id):
    # CAMBIO IMPORTANTE: El QR apunta a la ruta de acceso directo (scan_kit_direct)
    url = url_for('scan_kit_direct', kit_id=kit_id, _external=True)
    img = qrcode.make(url)
    buf = io.BytesIO()
    img.save(buf, format='PNG')
    buf.seek(0)
    return send_file(buf, mimetype='image/png', as_attachment=True, download_name=f'Kit_{kit_id}_QR.png')

# --- SUBIR Y LEER QR DESDE PC ---
#@app.route('/process_qr_image', methods=['POST'])
#def process_qr_image():
  #  if 'user_id' not in session: return redirect(url_for('login'))
  #  if 'file' not in request.files:
  #      return "No se encontró ningún archivo.", 400
  #  file = request.files['file']
  #  if file.filename == '':
  #      return "Archivo vacío.", 400
    
   # try:
        #img = Image.open(file.stream)
       # decoded_objects = decode(img)
       # if not decoded_objects:
        #    return "No se pudo leer el código QR en la imagen.", 400
        
       # data = decoded_objects[0].data.decode('utf-8')
        # Buscamos tanto /kit/ como /scan/ para encontrar el ID
       # match = re.search(r'/(?:kit|scan)/(\d+)', data)
        #if match:
           # kit_id = int(match.group(1))
            # Verificar permisos del usuario
           # if session['role'] != 'admin' and session['assigned_kit_id'] != kit_id:
                #return "No tienes permiso para acceder a este kit.", 403
            # Verificar si es admin o tiene su kit asignado
            #if session['role'] == 'admin':
                #return redirect(url_for('manage_kit', kit_id=kit_id))
           # else:
                #return redirect(url_for('scan_kit_direct', kit_id=kit_id))
        #else:
            #return "El QR escaneado no pertenece a este sistema.", 400
    #except Exception as e:
        #return f"Error al procesar la imagen: {str(e)}", 400

# --- ADMIN: Crear un usuario ---
@app.route('/api/admin/add_kit_user', methods=['POST'])
def add_kit_user():
    if 'user_id' not in session or session['role'] != 'admin': return jsonify({'error': 'No autorizado'}), 401
    data = request.get_json()
    username = data.get('username', '').strip()
    password = data.get('password', '').strip()
    kit_id = data.get('kit_id')
    display_name = data.get('display_name', '').strip()
    if not username or not password or not kit_id: return jsonify({'error': 'Faltan datos obligatorios'}), 400
    try:
        conn = get_db()
        conn.execute("INSERT INTO users (username, password, display_name, role, assigned_kit_id) VALUES (?, ?, ?, ?, ?)", (username, password, display_name, 'user', kit_id))
        conn.commit()
        conn.close()
        return jsonify({'success': True, 'username': username, 'kit_id': kit_id})
    except sqlite3.IntegrityError:
        return jsonify({'error': 'Este nombre de usuario ya existe'}), 400

# --- API ACTUALIZAR INVENTARIO ---
@app.route('/api/update_parts/<int:kit_id>', methods=['POST'])
def update_parts(kit_id):
    if 'user_id' not in session: return jsonify({'error': 'No autorizado'}), 401
    if session['role'] != 'admin' and session['assigned_kit_id'] != kit_id: return jsonify({'error': 'No autorizado'}), 401
    data = request.get_json()
    parts_data = data.get('parts', {})
    conn = get_db()
    missing_parts = 0
    for part_id, actual_qty in parts_data.items():
        conn.execute("UPDATE kit_part_status SET actual_qty = ? WHERE kit_id = ? AND part_id = ?", (actual_qty, kit_id, part_id))
        expected = conn.execute("SELECT expected_qty FROM part_master WHERE id = ?", (part_id,)).fetchone()
        if expected:
            if actual_qty < expected['expected_qty']: missing_parts += 1
    new_status = "Incompleto" if missing_parts > 0 else "Completo"
    conn.execute("UPDATE kits SET status = ?, last_inventory_date = ? WHERE id = ?", (new_status, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), kit_id))
    conn.commit()
    conn.close()
    return jsonify({'success': True, 'new_status': new_status, 'missing': missing_parts})

if __name__ == '__main__':
    # Importante: host='0.0.0.0' permite que el celular se conecte a través de la IP local
    app.run(host='0.0.0.0', debug=True, port=5000)