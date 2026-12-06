import 'dart:async';

import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../config/env.dart';
import '../storage/token_storage.dart';
import 'api_exception.dart';

class ApiClient {
  ApiClient({required String baseUrl, required TokenStorage tokens, Dio? dio})
    : _dio =
          dio ??
          Dio(
            BaseOptions(
              baseUrl: baseUrl,
              connectTimeout: const Duration(seconds: 10),
              receiveTimeout: const Duration(seconds: 20),
              contentType: Headers.jsonContentType,
            ),
          ) {
    _dio.interceptors.add(
      InterceptorsWrapper(
        onRequest: (options, handler) async {
          final token = await tokens.read();

          if (token != null) {
            options.headers['Authorization'] = 'Bearer $token';
          }

          handler.next(options);
        },
        onError: (error, handler) async {
          if (error.response?.statusCode == 401) {
            await tokens.clear();
            _unauthorized.add(null);
          }

          handler.next(error);
        },
      ),
    );
  }

  final Dio _dio;

  final _unauthorized = StreamController<void>.broadcast();

  Stream<void> get unauthorized => _unauthorized.stream;

  // GET request
  Future<dynamic> get(String path, {Map<String, dynamic>? query}) =>
      _send(() => _dio.get<dynamic>(path, queryParameters: query));

  // POST request
  Future<dynamic> post(String path, {Object? data}) =>
      _send(() => _dio.post<dynamic>(path, data: data));

  // PATCH request
  Future<dynamic> patch(String path, {Object? data}) =>
      _send(() => _dio.patch<dynamic>(path, data: data));

  // DELETE request
  Future<dynamic> delete(String path, {Object? data}) =>
      _send(() => _dio.delete<dynamic>(path, data: data));

  // Multipart image upload for AI medicine recognition
  Future<dynamic> uploadImage(
    String path, {
    required List<int> bytes,
    required String filename,
    required String contentType,
    CancelToken? cancelToken,
  }) {
    final formData = FormData.fromMap({
      'file': MultipartFile.fromBytes(
        bytes,
        filename: filename,
        contentType: DioMediaType.parse(contentType),
      ),
    });

    return _send(
      () => _dio.post<dynamic>(
        path,
        data: formData,
        cancelToken: cancelToken,
        options: Options(
          contentType: Headers.multipartFormDataContentType,
          receiveTimeout: const Duration(minutes: 21),
          sendTimeout: const Duration(seconds: 60),
        ),
      ),
    );
  }

  // Common API response and error handling
  Future<dynamic> _send(Future<Response<dynamic>> Function() request) async {
    try {
      return (await request()).data;
    } on DioException catch (error) {
      throw ApiException.fromDio(error);
    }
  }
}

final apiClientProvider = Provider<ApiClient>(
  (ref) => ApiClient(
    baseUrl: Env.apiBaseUrl,
    tokens: ref.watch(tokenStorageProvider),
  ),
);
