import 'package:flutter/services.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:image_picker/image_picker.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/routing/routes.dart';
import '../../../../app/shell/top_bar_actions.dart';
import '../../../../app/theme/app_breakpoints.dart';
import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/widgets/feedback/notice_banner.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';
import '../providers/scan_providers.dart';
import '../widgets/scan_frame.dart';
import '../widgets/scan_tips.dart';

/// S9 Scan or upload a prescription (doc/UI_DESIGN_SPEC.md §7). Uses the
/// system camera (with its own flash control) or the gallery, then shows
/// the photo with Retake and Continue (D-030).
class ScanPrescriptionScreen extends ConsumerStatefulWidget {
  const ScanPrescriptionScreen({super.key});

  @override
  ConsumerState<ScanPrescriptionScreen> createState() =>
      _ScanPrescriptionScreenState();
}

class _ScanPrescriptionScreenState
    extends ConsumerState<ScanPrescriptionScreen> {
  Uint8List? _photo;
  String? _error;

  Future<void> _pick(ImageSource source) async {
    try {
      final file = await ref
          .read(imagePickerProvider)
          .pickImage(source: source, maxWidth: 2400, imageQuality: 90);
      if (file == null) return;
      final bytes = await file.readAsBytes();
      setState(() {
        _photo = bytes;
        _error = null;
      });
    } on PlatformException catch (e) {
      setState(() {
        _error = e.code.contains('denied')
            ? 'MediGuard needs permission to use your ${source == ImageSource.camera ? 'camera' : 'photos'}. '
                  'Allow it in your device settings, or choose the other option below.'
            : "That photo couldn't be opened. Try again or choose a different one.";
      });
    }
  }

  void _continue() {
    ref.read(scanPhotoProvider.notifier).set(_photo!);
    context.go(Routes.scanReview);
  }

  @override
  Widget build(BuildContext context) {
    final picker = ref.watch(imagePickerProvider);
    final canUseCamera = picker.supportsImageSource(ImageSource.camera);
    final wide = context.windowSize != WindowSize.compact;
    final text = Theme.of(context).textTheme;
    final hasPhoto = _photo != null;

    final guidance = Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        if (hasPhoto)
          Text(
            'Can you read every word? If not, retake it.',
            style: text.bodyMedium,
          )
        else
          const ScanTips(),
        if (_error != null) ...[
          const SizedBox(height: AppSpacing.xs),
          NoticeBanner(message: _error!, tone: NoticeTone.error),
        ],
      ],
    );

    // Actions are pinned above the tab bar so they never scroll away.
    final actions = Row(
      children: [
        if (hasPhoto) ...[
          Expanded(
            child: OutlinedButton.icon(
              onPressed: () => setState(() => _photo = null),
              icon: const Icon(AppIcons.camera, size: 20),
              label: const Text('Retake'),
            ),
          ),
          const SizedBox(width: AppSpacing.xs),
          Expanded(
            child: FilledButton(
              onPressed: _continue,
              child: const Text('Continue'),
            ),
          ),
        ] else ...[
          if (canUseCamera) ...[
            Expanded(
              child: FilledButton.icon(
                onPressed: () => _pick(ImageSource.camera),
                icon: const Icon(AppIcons.camera, size: 20),
                label: const Text('Take photo'),
              ),
            ),
            const SizedBox(width: AppSpacing.xs),
          ],
          Expanded(
            child: canUseCamera
                ? OutlinedButton.icon(
                    onPressed: () => _pick(ImageSource.gallery),
                    icon: const Icon(AppIcons.gallery, size: 20),
                    label: const Text('Upload photo'),
                  )
                : FilledButton.icon(
                    onPressed: () => _pick(ImageSource.gallery),
                    icon: const Icon(AppIcons.gallery, size: 20),
                    label: const Text('Upload photo'),
                  ),
          ),
        ],
      ],
    );

    return AppScaffold(
      title: 'Scan prescription',
      actions: const [TopBarActions()],
      maxWidth: 960,
      bottomAction: ConstrainedBox(
        constraints: const BoxConstraints(maxWidth: AppSizes.maxFormWidth),
        child: actions,
      ),
      body: wide
          ? Row(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Expanded(child: ScanFrame(photo: _photo)),
                const SizedBox(width: AppSpacing.xl),
                Expanded(child: guidance),
              ],
            )
          : Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              children: [
                ScanFrame(photo: _photo),
                const SizedBox(height: AppSpacing.sm),
                guidance,
              ],
            ),
    );
  }
}
