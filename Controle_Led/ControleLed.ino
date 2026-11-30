#include <WiFi.h>
#include <PubSubClient.h>

const char* ssid = "Redmi 12C";
const char* password = "Toyota22";

const char* mqtt_host = "10.124.153.192";
const int mqtt_port = 1883;

const char* topic_led = "teste/comando";
const char* topic_status = "teste/status";

const int ledPin = 2;

WiFiClient espClient;
PubSubClient mqtt(espClient);

void callback(char* topic, byte* payload, unsigned int length) {
  String message;
  for (int i = 0; i < length; i++) {
    message += (char)payload[i];
  }

  Serial.println("RECEBIDO: " + String(topic) + " | " + message);

  if (message == "LED_ON") {
    digitalWrite(ledPin, HIGH);   // acende
    mqtt.publish(topic_status, "LED LIGADO");
  } else if (message == "LED_OFF") {
    digitalWrite(ledPin, LOW);    // apaga
    mqtt.publish(topic_status, "LED DESLIGADO");
  }   
}

void setup() {
  pinMode(ledPin, OUTPUT);
  digitalWrite(ledPin, HIGH);  // começa apagado
  Serial.begin(115200);
}

void loop() {
  if (WiFi.status() != WL_CONNECTED) {
    Serial.print("Conectando WiFi");
    WiFi.begin(ssid, password);
    while (WiFi.status() != WL_CONNECTED) {
      delay(500);
      Serial.print(".");
    }
    Serial.println("\nWiFi OK, IP: " + WiFi.localIP().toString());
    mqtt.setServer(mqtt_host, mqtt_port);
    mqtt.setCallback(callback);
  }

  if (!mqtt.connected()) {
    Serial.print("Conectando MQTT");
    if (mqtt.connect("esp32-prototipo")) {
      mqtt.subscribe(topic_led);
      mqtt.publish(topic_status, "ESP32 conectado ao broker");
      Serial.println(" OK");
    } else {
      Serial.print(" falhou, rc=");
      Serial.print(mqtt.state());
      Serial.println(" - tentando de novo em 2s");
      delay(2000);
    }
  }

  mqtt.loop();
}   