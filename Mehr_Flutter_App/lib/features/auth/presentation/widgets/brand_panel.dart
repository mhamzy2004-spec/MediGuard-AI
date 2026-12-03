import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/assets/app_assets.dart';
import '../../../../core/widgets/media/app_image.dart';

/// Desktop-only left panel on the sign-in screens: what the app does, in
/// three plain sentences.
class BrandPanel extends StatelessWidget {
  const BrandPanel({super.key});

  static const _points = [
    (
      AppIcons.scan,
      'Scan a prescription and check every detail before it is saved.',
    ),
    (
      AppIcons.due,
      'Get reminded when a dose is due, and record what you took.',
    ),
    (AppIcons.caregiver, 'Let a family member keep an eye on your medicines.'),
  ];

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final text = Theme.of(context).textTheme;
    final ink = scheme.onPrimaryContainer;

    return Container(
      margin: const EdgeInsets.all(AppSpacing.md),
      padding: const EdgeInsets.all(AppSpacing.xxxl),
      decoration: BoxDecoration(
        color: scheme.primaryContainer,
        borderRadius: BorderRadius.circular(AppRadius.sheet),
      ),
      alignment: Alignment.centerLeft,
      child: SingleChildScrollView(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              children: [
                const AppImage(
                  AppAssets.logoMark,
                  width: 48,
                  height: 48,
                  borderRadius: 12,
                ),
                const SizedBox(width: AppSpacing.sm),
                Flexible(
                  child: Text(
                    'MediGuard AI',
                    style: text.titleLarge?.copyWith(color: ink),
                  ),
                ),
              ],
            ),
            const SizedBox(height: AppSpacing.xxxl),
            Text(
              'Your prescriptions, doses and reminders in one place.',
              style: text.displaySmall?.copyWith(color: ink),
            ),
            const SizedBox(height: AppSpacing.xxl),
            for (final (icon, line) in _points)
              Padding(
                padding: const EdgeInsets.only(bottom: AppSpacing.lg),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Icon(icon, color: ink),
                    const SizedBox(width: AppSpacing.sm),
                    Expanded(
                      child: Text(
                        line,
                        style: text.bodyLarge?.copyWith(color: ink),
                      ),
                    ),
                  ],
                ),
              ),
          ],
        ),
      ),
    );
  }
}
