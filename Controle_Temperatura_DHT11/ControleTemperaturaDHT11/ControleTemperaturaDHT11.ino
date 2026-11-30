#include <DHT.h>
#include <WiFi.h>
#include <PubSubClient.h>

const char* ssid = "IC_top";
const char* password = "vai_curintia";

const char* mqtt_host = "192.168.0.101";
const int mqtt_port = 1883;
const char* mqtt_client_id = "esp32-dht11";

const char* topic_dht11 = "teste/dht11";

WiFiClient espClient;
PubSubClient mqtt(espClient);

// Mantido no pino 4 para evitar conflitos de boot
#define DHTPIN 4 
#define DHTTYPE DHT11

DHT dht(DHTPIN, DHTTYPE);

unsigned long ultimaLeitura = 0;
const unsigned long INTERVALO = 2000; 

void conectaWiFi() {
  Serial.print("Conectando ao WiFi");
  WiFi.mode(WIFI_STA);
  WiFi.begin(ssid, password);
  
  int tentativas = 0;
  while (WiFi.status() != WL_CONNECTED && tentativas < 20) {
    delay(500);
    Serial.print(".");
    tentativas++;
  }
  
  if (WiFi.status() == WL_CONNECTED) {
    Serial.println("\nWiFi Conectado!");
    Serial.print("IP: ");
    Serial.println(WiFi.localIP());
  } else {
    Serial.println("\nFalha ao conectar no WiFi. Tentando novamente no loop...");
  }
}

void conectaMQTT() {
  while (!mqtt.connected()) {
    delay(500);
    Serial.print("Conectando ao broker MQTT...");
    if (mqtt.connect(mqtt_client_id)) {
      Serial.println("OK");
    } else {
      Serial.print("falhou, rc=");
      Serial.print(mqtt.state());
      Serial.println(" - nova tentativa em 5s");
      delay(5000);
    }
  }
}

void setup() {
  Serial.begin(115200);
  delay(1000); 
  
  Serial.println("Inicializando sensor DHT11...");
  dht.begin();

  mqtt.setServer(mqtt_host, mqtt_port);
  conectaWiFi();
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) {
    conectaWiFi();
    return; 
  }
  
  if (!mqtt.connected()) {
    conectaMQTT();
  }
  
  mqtt.loop(); 

  unsigned long agora = millis();
  if (agora - ultimaLeitura < INTERVALO) return;
  ultimaLeitura = agora;

  float umidade = dht.readHumidity();
  float temperatura = dht.readTemperature();

  if (isnan(umidade) || isnan(temperatura)) {
    Serial.println("Falha ao ler do sensor DHT! Verifique a fiação.");
    return;
  }

  // CORRIGIDO: Alocado espaço de memória correto para a string JSON
  char payload[64];
  snprintf(payload, sizeof(payload),
           "{\"temperatura\":%.1f,\"umidade\":%.1f}", temperatura, umidade);

  if (mqtt.publish(topic_dht11, payload)) {
    Serial.print("Publicado: ");
    Serial.println(payload);
  } else {
    Serial.println("Falha ao publicar");
  }
}
