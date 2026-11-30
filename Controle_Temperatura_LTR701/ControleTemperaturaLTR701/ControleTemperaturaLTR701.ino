//Programa para simulação de controle de temperatura do kit LTR701
//Feito para ESP-WROOM-32 (DEVKIT V1) com DAC
//A temperatura é modelada através da função de transferência e o controle é um PI
//Tem set point inicial e este pode ser alterado via serial
//Controlador Proporcional-Integral

#include <WiFi.h>
#include <PubSubClient.h>

const char* ssid = "IC_top";
const char* password = "vai_curintia";

const char* mqtt_host = "192.168.0.100";
const int mqtt_port = 1883;
const char* mqtt_client_id = "esp32-pi";

const char* topic_pi = "teste/PI";
const char* topic_comando = "teste/PI/comando";
const char* topic_setpoint = "teste/PI/setpoint";

WiFiClient espClient;
PubSubClient mqtt(espClient);

bool sistemaLigado = true;

unsigned long ultimaLeitura = 0;
const unsigned long INTERVALO = 500;

//Variáveis
// Cria o ponteiro para o timer de hardware nativo do ESP32
hw_timer_t *meuTimer = NULL;

// Variáveis "volatile" usadas dentro da função de interrupção
volatile float setpoint, erro, sinal_controle;
volatile double Ts, Tinicial, xT0, xT1, yT0, yT1;
volatile double a0, a1, b0, b1;
//controlador PI
volatile float Kp, Ki, I; 
volatile bool flag_controle;

// funções para conexões com mqtt e wifi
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

      mqtt.subscribe(topic_comando);
      mqtt.subscribe(topic_setpoint);

      Serial.print("Inscrito em: ");
      Serial.println(topic_comando);

      Serial.print("Inscrito em: ");
      Serial.println(topic_setpoint);
    } else {
      Serial.print("falhou, rc=");
      Serial.print(mqtt.state());
      Serial.println(" - nova tentativa em 5s");
      delay(5000);
    }
  }
}

//callback do botao de on e off
void callback(char* topic, byte* payload, unsigned int length) {

  String mensagem;

  for (unsigned int i = 0; i < length; i++) {
    mensagem += (char)payload[i];
  }

  if (strcmp(topic, topic_comando) == 0) {

    if (mensagem == "ON") {
      sistemaLigado = true;
      flag_controle = true;
      Serial.println("Sistema ligado");
    }
    else if (mensagem == "OFF") {
      sistemaLigado = false;
      flag_controle = false;
      Serial.println("Sistema desligado");
    }

  }

  else if (strcmp(topic, topic_setpoint) == 0) {

    float novoSetpoint = mensagem.toFloat();

    if (novoSetpoint >= 0 && novoSetpoint <= 50) {
      setpoint = novoSetpoint;

      Serial.print("Novo setpoint: ");
      Serial.println(setpoint);
    }
  }
}

// Função executada estritamente quando o tempo esgota (ISR)
void IRAM_ATTR controle(){

  if(!sistemaLigado) {
    sinal_controle = 0;
  }
  //satura o valor do setpoint
  if(setpoint > 50.0){
    setpoint = 50.0;
  }
  if(setpoint < 0.0){
    setpoint = 0.0;
  }
  //erro
  erro = setpoint - yT0;
  //se a flag está ativa ele roda o PI
  if(flag_controle){
    //Controlador PI com integrador de Euler
    I = I + (erro*Ki*Ts);
    sinal_controle = (Kp*erro) + I;
    //saturação do sinal de controle
    if(sinal_controle > 10.0){
      sinal_controle = 10.0;
    }
    if(sinal_controle < 0.0){
      sinal_controle = 0.0;
    }
  }
  //senão ele mantém o aquecedor desligado
  else{
    sinal_controle = 0.0;
  }
  //modelo do kit
  xT1 = xT0;
  xT0 = sinal_controle;
  yT1 = yT0;
  yT0 = (1.0/a0)*((b0*xT0)+(b1*xT1)-(a1*yT1));
  //apenas para a temperatura não ficar abaixo da inicial quando o controle está desligado, pois ela vai caindo aos poucos
  if((!flag_controle)&&(yT0 < Tinicial)){
    yT0 = Tinicial;
  }

}

void setup() {
  // put your setup code here, to run once:
  Serial.begin(115200);
  Serial.println("Set point, Temperatura, Erro");
  // Configura o timer 0 (ou o próximo timer disponível) com uma frequência de 1 MHz
  meuTimer = timerBegin(1000000);
  // Anexa a função de interrupção (controle) ao timer
  timerAttachInterrupt(meuTimer, &controle);
  // Define o alarme para disparar a cada 100.000 de ticks (1 milhão de microsegundos = 1 segundo)
  // O terceiro parâmetro 'true' faz o timer reiniciar automaticamente (auto-reload)
  // O quarto parâmetro faz o timer reiniciar a contagem em 0
  timerAlarm(meuTimer, 10000, true, 0);

  mqtt.setServer(mqtt_host, mqtt_port);
  mqtt.setCallback(callback);
  conectaWiFi();

  // Inicialização de variáveis
  flag_controle = false;
  setpoint = 30.0;
  Ts = 0.01; //100 ms
  Kp = 0.8;
  Ki = 0.3;
  Tinicial = 15.0;
  xT0 = 0.0;
  xT1 = 0.0;
  yT0 = Tinicial;
  yT1 = 0.0;
  I = 0.0;
  sinal_controle = 0.0;
  b0 = 0.01097889;
  b1 = 0.01097889;
  a0 = 1.0;
  a1 = -0.99616138;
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

  // put your main code here, to run repeatedly:
  Serial.print(setpoint);
  Serial.print(",");
  Serial.print(yT0);
  Serial.print(",");
  Serial.print(erro);
  Serial.print(",");
  Serial.println(sinal_controle);
  delay(50);  
  if (Serial.available()) {
    // read the incoming byte:
    float number = Serial.parseFloat();
    if(number != 0){
      setpoint = number;
    }
  }

  if (millis() - ultimaLeitura >= INTERVALO) {

      ultimaLeitura = millis();

      char payload[120];

      sprintf(payload,
      "{\"setpoint\":%.2f,\"temperatura\":%.2f,\"erro\":%.2f}",
      setpoint,
      yT0,
      erro);
      Serial.println(payload);

      mqtt.publish(topic_pi, payload);
  }
}


