import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/routing/routes.dart';
import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/widgets/layout/app_card.dart';

/// The single secondary action on Home (D-043): a soft-tint row that opens
/// the Scan tab.
class AddPrescriptionTile extends StatelessWidget {
  const AddPrescriptionTile({super.key});

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final text = Theme.of(context).textTheme;
    return AppCard(
      color: scheme.primaryContainer,
      semanticLabel: 'Add prescription. Scan or upload a photo',
      onTap: () => context.go(Routes.scan),
      padding: const EdgeInsets.symmetric(
        horizontal: AppSpacing.md,
        vertical: AppSpacing.sm,
      ),
      child: Row(
        children: [
          CircleAvatar(
            radius: 22,
            backgroundColor: scheme.surface,
            child: Icon(AppIcons.add, color: scheme.primary),
          ),
          const SizedBox(width: AppSpacing.sm),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  'Add prescription',
                  style: text.titleMedium?.copyWith(
                    color: scheme.onPrimaryContainer,
                  ),
                ),
                Text('Scan or upload a photo', style: text.bodyMedium),
              ],
            ),
          ),
          Icon(AppIcons.next, color: scheme.onPrimaryContainer),
        ],
      ),
    );
  }
}
