import 'package:dio/dio.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:intelligent_medication_assistant/core/network/api_exception.dart';

DioException _error(int? status, [Object? data]) {
  final options = RequestOptions(path: '/x');
  return DioException(
    requestOptions: options,
    response: status == null
        ? null
        : Response(requestOptions: options, statusCode: status, data: data),
  );
}

void main() {
  test('no response maps to a network error with guidance', () {
    final e = ApiException.fromDio(_error(null));
    expect(e.kind, ApiErrorKind.network);
    expect(e.message, contains('Check your connection'));
  });

  test('FastAPI string detail is shown as-is', () {
    final e = ApiException.fromDio(
      _error(409, {'detail': 'Email already registered'}),
    );
    expect(e.kind, ApiErrorKind.conflict);
    expect(e.message, 'Email already registered');
    expect(e.statusCode, 409);
  });

  test('422 validation list uses the first message without the prefix', () {
    final e = ApiException.fromDio(
      _error(422, {
        'detail': [
          {
            'loc': ['body', 'full_name'],
            'msg': 'Value error, Invalid full name',
            'type': 'value_error',
          },
        ],
      }),
    );
    expect(e.kind, ApiErrorKind.validation);
    expect(e.message, 'Invalid full name');
  });

  test('401 without detail falls back to a log-in-again message', () {
    final e = ApiException.fromDio(_error(401));
    expect(e.kind, ApiErrorKind.unauthorized);
    expect(e.message, contains('Log in again'));
  });

  test('5xx maps to a server error', () {
    expect(ApiException.fromDio(_error(503)).kind, ApiErrorKind.server);
  });
}
