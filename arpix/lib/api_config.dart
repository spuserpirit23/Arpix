/// Change baseUrl to your server IP when testing on a real device
class ApiConfig {
  // Android emulator → host machine
  static const String baseUrl = 'https://enforcer-lukewarm-hasty.ngrok-free.dev';
  // Real device on same WiFi — replace with your PC's local IP:
  // static const String baseUrl = 'http://192.168.1.x:8000';

  static const int sceneDetectIntervalMs = 2000; // detect scene every 2s
  static const int imageWidth = 320;
  static const int imageHeight = 240;
  static const int jpegQuality = 60;
  static const int requestTimeoutMs = 3000;
}
