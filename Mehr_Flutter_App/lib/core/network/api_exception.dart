import 'package:dio/dio.dart';

enum ApiErrorKind {
  network,
  unauthorized,
  forbidden,
  notFound,
  conflict,
  validation,
  server,
  unknown,
}

/// The only error type repositories throw (D-006). [message] is safe to show
/// to the user as-is.
class ApiException implements Exception {
  const ApiException(this.kind, this.message, {this.statusCode});

  factory ApiException.fromDio(DioException error) {
    final response = error.response;
    if (response == null) {
      return const ApiException(
        ApiErrorKind.network,
        "Can't reach the server. Check your connection and try again.",
      );
    }
    final status = response.statusCode ?? 0;
    final detail = _detail(response.data);
    final kind = switch (status) {
      401 => ApiErrorKind.unauthorized,
      403 => ApiErrorKind.forbidden,
      404 => ApiErrorKind.notFound,
      409 => ApiErrorKind.conflict,
      400 || 422 => ApiErrorKind.validation,
      >= 500 => ApiErrorKind.server,
      _ => ApiErrorKind.unknown,
    };
    final fallback = switch (kind) {
      ApiErrorKind.unauthorized => 'Your session has ended. Log in again.',
      ApiErrorKind.forbidden => "You don't have permission to do this.",
      ApiErrorKind.server => 'The server had a problem. Try again in a moment.',
      _ => 'Something went wrong. Try again.',
    };
    return ApiException(kind, detail ?? fallback, statusCode: status);
  }

  final ApiErrorKind kind;
  final String message;
  final int? statusCode;

  /// Reads FastAPI's `detail`: a string, or a list of validation errors.
  static String? _detail(Object? data) {
    if (data is! Map) return null;
    final detail = data['detail'];
    if (detail is String && detail.isNotEmpty) return detail;
    if (detail is List && detail.isNotEmpty) {
      final first = detail.first;
      if (first is Map && first['msg'] is String) {
        return (first['msg'] as String).replaceFirst('Value error, ', '');
      }
    }
    return null;
  }

  @override
  String toString() => 'ApiException($kind, $statusCode): $message';
}
