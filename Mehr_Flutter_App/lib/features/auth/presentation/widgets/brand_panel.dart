
import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/assets/app_assets.dart';
import '../../../../core/widgets/media/app_image.dart';

/// Desktop branding panel for MediGuard AI authentication screens.
class BrandPanel extends StatelessWidget {
  const BrandPanel({super.key});

  static const _points = [
    (
      AppIcons.scan,
      'Scan prescriptions and review extracted medication details.',
    ),
    (
      AppIcons.due,
      'Manage your medication schedules and reminders.',
    ),
    (
      AppIcons.caregiver,
      'Stay connected with your caregiver.',
    ),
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
      alignment: Alignment.center,
      child: SingleChildScrollView(
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // MediGuard AI logo
            const Center(
              child: AppImage(
                AppAssets.logoMark,
                width: 280,
                height: 280,
                fit: BoxFit.contain,
                borderRadius: 24,
              ),
            ),

            const SizedBox(height: AppSpacing.xxl),

            // Brand headline
            Center(
              child: Text(
                'Intelligent medication management, made simpler.',
                style: text.displaySmall?.copyWith(
                  color: ink,
                ),
                textAlign: TextAlign.center,
              ),
            ),

            const SizedBox(height: AppSpacing.xxl),

            // Application features
            for (final (icon, line) in _points)
              Padding(
                padding: const EdgeInsets.only(
                  bottom: AppSpacing.lg,
                ),
                child: Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Icon(icon, color: ink),
                    const SizedBox(width: AppSpacing.sm),
                    Expanded(
                      child: Text(
                        line,
                        style: text.bodyLarge?.copyWith(
                          color: ink,
                        ),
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
