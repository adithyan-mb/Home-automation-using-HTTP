const char* ssid = "realmegt";
const char* password = "network@gtneo3";
#include <WiFi.h>
#include <HTTPClient.h>
#include <ArduinoJson.h>
String Local_url="http://10.251.37.146:5000/";

int ldr_value=100;
# define LED 14
HTTPClient http;
int tick=0;
volatile bool update_flag=0;
int instruction_delay_limit=200;

void button_isr()
{
     update_flag=1;

}

void setup() {

    
    pinMode(LED, OUTPUT);

    pinMode(0, INPUT_PULLUP);
    attachInterrupt(digitalPinToInterrupt(0), button_isr, FALLING);

    
    Serial.begin(115200);
    WiFi.begin(ssid, password);
    tick=0;
    
     while(WiFi.status() != WL_CONNECTED){
        Serial.print(".");
        delay(100);

     }
     Serial.println("\nconnected !");
     

}

void get_instruction()
{

  http.begin(Local_url+"instruction");
  int httpResponseCode = http.GET();

    if(httpResponseCode>0)
    {       Serial.println("http response code :"+String(httpResponseCode  ));

        String body = http.getString();
        Serial.println(body);
      

           delay(1000);

        JsonDocument doc;
        DeserializationError err = deserializeJson(doc, body);

        if(err)
        {
            Serial.println("JSON parse failed");
            http.end();
            return;
        }

        int led = doc["led"].as<int>();

         digitalWrite(LED, led);  
    }
    else
       Serial.println("http response code not found");

   http.end();

}

void post_data()
{
    Serial.println("IN post Fucntion");
    http.begin(Local_url+"data");
    http.addHeader("Content-Type", "application/json");
 
    //upadting ldr sensor value;
        ldr_value=ldr_value+100;

   JsonDocument doc;
   doc["ldr"] = "ldr";
   doc["value"] = ldr_value;
   String jsonBody;
   serializeJson(doc, jsonBody);

  
  int responseCode = http.POST(jsonBody);

  if (responseCode ==400) 
    Serial.println("POST response: " + String(responseCode));

    if (responseCode == 200 || responseCode == 201) {
      Serial.println("Data uploaded: " + http.getString());
    }
  
  
  http.end();

}


void loop() {
  // put your main code here, to run repeatedly:

  if(WiFi.status()==WL_CONNECTED)
  {
        tick++;

  
         if (tick>instruction_delay_limit)
         {
         Serial.println("getting instruction code triggeres ! \n");
         get_instruction();
         tick=0;

         }
        
  
  // POST request only if there is an update 
    if(update_flag)
     {
         
         post_data();
         update_flag=0;
      }

  
    
      

  }

   delay(50);

   
}
