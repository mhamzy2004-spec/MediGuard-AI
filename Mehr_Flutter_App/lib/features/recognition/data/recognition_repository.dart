import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import '../../../core/network/api_client.dart';
import 'recognition_result.dart';

class RecognitionRepository {
  const RecognitionRepository(this._client);

  final ApiClient _client;

  Future<RecognitionResult> recognize({
    required Uint8List bytes,
    required String filename,
    required String contentType,
    CancelToken? cancelToken,
  }) async {
    if (bytes.isEmpty) {
      throw const FormatException('Image is empty');
    }

    if (bytes.length > 10 * 1024 * 1024) {
      throw const FormatException('Image must be smaller than 10 MB');
    }

    if (contentType != 'image/jpeg' && contentType != 'image/png') {
      throw const FormatException('Only JPEG and PNG images are supported');
    }

    final response = await _client.uploadImage(
      '/medicines/recognize',
      bytes: bytes,
      filename: filename,
      contentType: contentType,
      cancelToken: cancelToken,
    );

    if (response is! Map) {
      throw const FormatException('Invalid server response');
    }

    return RecognitionResult.fromJson(Map<String, dynamic>.from(response));
  }
}

final recognitionRepositoryProvider = Provider<RecognitionRepository>((ref) {
  return RecognitionRepository(ref.watch(apiClientProvider));
});
