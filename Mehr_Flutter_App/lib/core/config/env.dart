import 'package:flutter/foundation.dart';

/// Build-time configuration via `--dart-define` (D-009, D-023).
///
/// - `API_BASE_URL`: backend address. Defaults to the host machine, which
///   the Android emulator reaches through 10.0.2.2.
/// - `DEMO_DATA`: `true`/`false`. Defaults to true on web, because the
///   backend has no CORS yet (G-04), and false elsewhere.
abstract final class Env {
  static const _apiBaseUrl = String.fromEnvironment('API_BASE_URL');
  static const _demoData = String.fromEnvironment('DEMO_DATA');

  static String get apiBaseUrl {
    if (_apiBaseUrl.isNotEmpty) return _apiBaseUrl;
    if (!kIsWeb && defaultTargetPlatform == TargetPlatform.android) {
      return 'http://10.0.2.2:8000';
    }
    return 'http://127.0.0.1:8000';
  }

  static bool get useDemoData =>
      _demoData.isEmpty ? kIsWeb : _demoData == 'true';
}
