import 'dart:typed_data';

import 'package:dio/dio.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:image_picker/image_picker.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/shell/top_bar_actions.dart';
import '../../../../app/theme/app_breakpoints.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/config/demo_mode.dart';
import '../../../../core/network/api_exception.dart';
import '../../../../core/widgets/feedback/notice_banner.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';
import '../../../auth/presentation/providers/session_provider.dart';
import '../../data/recognition_repository.dart';
import '../../data/recognition_result.dart';
import '../widgets/medicine_scan_frame.dart';
import '../widgets/medicine_scan_tips.dart';
import '../widgets/recognition_result_card.dart';

class MedicineScanScreen extends ConsumerStatefulWidget {
  const MedicineScanScreen({super.key});

  @override
  ConsumerState<MedicineScanScreen> createState() => _MedicineScanScreenState();
}

class _MedicineScanScreenState extends ConsumerState<MedicineScanScreen> {
  final ImagePicker _picker = ImagePicker();

  Uint8List? _photo;
  String? _filename;
  String? _contentType;
  String? _error;

  RecognitionResult? _result;
  CancelToken? _cancelToken;

  bool _loading = false;
  bool _picking = false;
  bool _confirmed = false;

  int _operation = 0;

  String? _detectContentType(Uint8List bytes) {
    if (bytes.length >= 3 &&
        bytes[0] == 0xff &&
        bytes[1] == 0xd8 &&
        bytes[2] == 0xff) {
      return 'image/jpeg';
    }

    const pngSignature = [137, 80, 78, 71, 13, 10, 26, 10];

    if (bytes.length >= 8) {
      var matches = true;

      for (var i = 0; i < 8; i++) {
        if (bytes[i] != pngSignature[i]) {
          matches = false;
          break;
        }
      }

      if (matches) return 'image/png';
    }

    return null;
  }

  Future<void> _pick(ImageSource source) async {
    if (_loading || _picking) return;

    final operation = ++_operation;

    setState(() {
      _picking = true;
      _error = null;
    });

    try {
      final file = await _picker.pickImage(
        source: source,
        maxWidth: 2400,
        imageQuality: 95,
      );

      if (file == null) return;

      if (await file.length() > 10 * 1024 * 1024) {
        throw const FormatException('Image must not exceed 10 MB.');
      }

      final bytes = await file.readAsBytes();
      final contentType = _detectContentType(bytes);

      if (contentType == null) {
        throw const FormatException('Please select a valid JPEG or PNG image.');
      }

      if (!mounted || operation != _operation) return;

      setState(() {
        _photo = bytes;
        _contentType = contentType;
        _filename = contentType == 'image/png'
            ? 'medicine.png'
            : 'medicine.jpg';

        _result = null;
        _confirmed = false;
      });
    } on FormatException catch (error) {
      if (!mounted || operation != _operation) return;

      setState(() => _error = error.message);
    } catch (_) {
      if (!mounted || operation != _operation) return;

      setState(() {
        _error = 'Unable to open the image. Check permissions or choose another photo.';
      });
    } finally {
      if (mounted && operation == _operation) {
        setState(() => _picking = false);
      }
    }
  }

  Future<void> _recognize() async {
    if (_photo == null ||
        _filename == null ||
        _contentType == null ||
        _loading ||
        _picking) {
      return;
    }

    if (ref.read(demoModeProvider)) {
      setState(() {
        _error = 'Live recognition requires a connected backend.';
      });
      return;
    }

    final userId = ref.read(sessionProvider).value?.id;

    if (userId == null) return;

    final operation = ++_operation;
    final token = CancelToken();

    _cancelToken = token;

    setState(() {
      _loading = true;
      _error = null;
      _result = null;
      _confirmed = false;
    });

    try {
      final result = await ref
          .read(recognitionRepositoryProvider)
          .recognize(
            bytes: _photo!,
            filename: _filename!,
            contentType: _contentType!,
            cancelToken: token,
          );

      if (!mounted ||
          operation != _operation ||
          ref.read(sessionProvider).value?.id != userId) {
        return;
      }

      setState(() => _result = result);
    } on ApiException catch (error) {
      if (!mounted || operation != _operation || token.isCancelled) {
        return;
      }

      setState(() {
        _error = switch (error.statusCode) {
          400 => 'Invalid or damaged medicine image.',
          413 => 'Image exceeds the 10 MB limit.',
          415 => 'Only JPEG and PNG images are supported.',
          503 => 'The AI service is busy or unavailable. Try again shortly.',
          504 => 'Recognition timed out. Please try again.',
          _ => error.message,
        };
      });
    } catch (_) {
      if (!mounted || operation != _operation || token.isCancelled) {
        return;
      }

      setState(() {
        _error =
            'Unable to process the recognition response. Please try again.';
      });
    } finally {
      if (mounted && operation == _operation) {
        setState(() {
          _loading = false;
          _cancelToken = null;
        });
      }
    }
  }

  void _cancel() {
    _operation++;
    _cancelToken?.cancel('Recognition cancelled');
    _cancelToken = null;

    setState(() {
      _loading = false;
      _error = null;
      _result = null;
      _confirmed = false;
    });
  }

  void _reset() {
    _operation++;
    _cancelToken?.cancel('Scan cleared');
    _cancelToken = null;

    setState(() {
      _photo = null;
      _filename = null;
      _contentType = null;
      _error = null;
      _result = null;
      _confirmed = false;
      _loading = false;
      _picking = false;
    });
  }

  @override
  void dispose() {
    _operation++;
    _cancelToken?.cancel('Screen closed');
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    ref.listen(sessionProvider, (previous, next) {
      if (previous?.value?.id != next.value?.id) {
        _reset();
      }
    });

    final wide = context.windowSize != WindowSize.compact;

    final canUseCamera = _picker.supportsImageSource(ImageSource.camera);

    final demo = ref.watch(demoModeProvider);

    final guidance = Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (demo)
          const Text('Live medicine recognition is unavailable in demo mode.'),
        if (_loading) ...[
          const LinearProgressIndicator(),
          const SizedBox(height: AppSpacing.md),
          Text(
            'Analyzing medicine packaging...',
            style: Theme.of(context).textTheme.titleMedium,
          ),
          const SizedBox(height: AppSpacing.xs),
          const Text(
            'The AI is comparing visual features and reading packaging text. The first scan may take longer.',
          ),
        ] else if (_result != null)
          RecognitionResultCard(
            result: _result!,
            confirmed: _confirmed,
            onConfirmationChanged: (value) {
              setState(() => _confirmed = value);
            },
          )
        else
          const MedicineScanTips(),

        if (_error != null) ...[
          const SizedBox(height: AppSpacing.sm),
          NoticeBanner(message: _error!, tone: NoticeTone.error),
        ],
      ],
    );

    final actions = Row(
      children: [
        if (_loading)
          Expanded(
            child: OutlinedButton(
              onPressed: _cancel,
              child: const Text('Cancel'),
            ),
          )
        else if (_photo != null) ...[
          Expanded(
            child: OutlinedButton(
              onPressed: _reset,
              child: Text(_result == null ? 'Retake' : 'New scan'),
            ),
          ),
          if (_result == null) ...[
            const SizedBox(width: AppSpacing.xs),
            Expanded(
              child: FilledButton(
                onPressed: demo ? null : _recognize,
                child: const Text('Recognize medicine'),
              ),
            ),
          ],
        ] else ...[
          if (canUseCamera) ...[
            Expanded(
              child: FilledButton.icon(
                onPressed: _picking ? null : () => _pick(ImageSource.camera),
                icon: const Icon(Icons.camera_alt_outlined),
                label: const Text('Take photo'),
              ),
            ),
            const SizedBox(width: AppSpacing.xs),
          ],
          Expanded(
            child: OutlinedButton.icon(
              onPressed: _picking ? null : () => _pick(ImageSource.gallery),
              icon: const Icon(Icons.photo_library_outlined),
              label: const Text('Upload photo'),
            ),
          ),
        ],
      ],
    );

    return AppScaffold(
      title: 'Scan medicine',
      subtitle: 'Identify medicine from its packaging',
      actions: const [TopBarActions()],
      maxWidth: 960,
      bottomAction: actions,
      body: wide
          ? Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Expanded(child: MedicineScanFrame(photo: _photo)),
                const SizedBox(width: AppSpacing.xl),
                Expanded(child: guidance),
              ],
            )
          : Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                MedicineScanFrame(photo: _photo),
                const SizedBox(height: AppSpacing.md),
                guidance,
              ],
            ),
    );
  }
}
