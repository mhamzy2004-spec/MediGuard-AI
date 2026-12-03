import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:intelligent_medication_assistant/core/network/api_client.dart';
import 'package:intelligent_medication_assistant/core/network/api_exception.dart';
import 'package:intelligent_medication_assistant/core/storage/token_storage.dart';
import 'package:mocktail/mocktail.dart';

class _MockTokens extends Mock implements TokenStorage {}

/// Answers every request with a fixed status and body, and records headers.
class _FakeAdapter implements HttpClientAdapter {
  _FakeAdapter(this.status, this.body);

  final int status;
  final String body;
  Map<String, dynamic>? lastHeaders;

  @override
  Future<ResponseBody> fetch(
    RequestOptions options,
    Stream<Uint8List>? _,
    Future<void>? _,
  ) async {
    lastHeaders = options.headers;
    return ResponseBody.fromString(
      body,
      status,
      headers: {
        Headers.contentTypeHeader: [Headers.jsonContentType],
      },
    );
  }

  @override
  void close({bool force = false}) {}
}

void main() {
  late _MockTokens tokens;

  setUp(() {
    tokens = _MockTokens();
    when(() => tokens.clear()).thenAnswer((_) async {});
  });

  ApiClient client(_FakeAdapter adapter) {
    final dio = Dio(BaseOptions(baseUrl: 'http://test'))
      ..httpClientAdapter = adapter;
    return ApiClient(baseUrl: 'http://test', tokens: tokens, dio: dio);
  }

  test('attaches the bearer token and returns decoded JSON', () async {
    when(() => tokens.read()).thenAnswer((_) async => 'abc');
    final adapter = _FakeAdapter(200, '{"status":"healthy"}');

    final data = await client(adapter).get('/health');

    expect(data, {'status': 'healthy'});
    expect(adapter.lastHeaders?['Authorization'], 'Bearer abc');
  });

  test('sends no auth header when signed out', () async {
    when(() => tokens.read()).thenAnswer((_) async => null);
    final adapter = _FakeAdapter(200, '{}');

    await client(adapter).get('/health');

    expect(adapter.lastHeaders?.containsKey('Authorization'), isFalse);
  });

  test('401 clears the stored token and throws ApiException', () async {
    when(() => tokens.read()).thenAnswer((_) async => 'expired');
    final adapter = _FakeAdapter(
      401,
      '{"detail":"Invalid or expired access token"}',
    );

    await expectLater(
      client(adapter).get('/auth/me'),
      throwsA(
        isA<ApiException>().having(
          (e) => e.kind,
          'kind',
          ApiErrorKind.unauthorized,
        ),
      ),
    );
    verify(() => tokens.clear()).called(1);
  });
}
