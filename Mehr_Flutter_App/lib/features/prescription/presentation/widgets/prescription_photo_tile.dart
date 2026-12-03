import 'dart:typed_data';

import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/widgets/layout/app_card.dart';
import '../../../../core/widgets/media/app_image.dart';

/// Thumbnail of the scanned prescription with a full-size view, so the
/// patient can compare every field with the original.
class PrescriptionPhotoTile extends StatelessWidget {
  const PrescriptionPhotoTile({super.key, required this.photo});

  static const _alt = 'Photo of your prescription';

  final Uint8List photo;

  void _showFull(BuildContext context) {
    showDialog<void>(
      context: context,
      builder: (context) => Dialog(
        insetPadding: const EdgeInsets.all(AppSpacing.md),
        child: Stack(
          children: [
            InteractiveViewer(
              maxScale: 5,
              child: AppImage.memory(photo, alt: _alt, fit: BoxFit.contain),
            ),
            Positioned(
              top: AppSpacing.xs,
              right: AppSpacing.xs,
              child: IconButton.filledTonal(
                tooltip: 'Close',
                icon: const Icon(AppIcons.close),
                onPressed: () => Navigator.pop(context),
              ),
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return AppCard(
      padding: const EdgeInsets.all(AppSpacing.sm),
      child: Row(
        children: [
          AppImage.memory(
            photo,
            alt: _alt,
            width: 72,
            height: 96,
            borderRadius: AppRadius.control,
          ),
          const SizedBox(width: AppSpacing.md),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Your prescription photo',
                  style: Theme.of(context).textTheme.titleSmall,
                ),
                TextButton.icon(
                  onPressed: () => _showFull(context),
                  icon: const Icon(AppIcons.zoom),
                  label: const Text('View full image'),
                ),
              ],
            ),
          ),
        ],
      ),
    );
  }
}
