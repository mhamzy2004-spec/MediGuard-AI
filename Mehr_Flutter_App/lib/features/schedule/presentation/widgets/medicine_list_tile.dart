import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_spacing.dart';
import '../../../../app/theme/app_text.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/status/status_chip.dart';
import '../../data/dose.dart';
import '../dose_status_ui.dart';

/// One dose as a list row (redesign brief §5): time in a fixed left
/// column, medicine and dose in the middle with the meal instruction below,
/// and a small status chip on the right. Usually shown inside a `DoseList`.
class MedicineListTile extends StatelessWidget {
  const MedicineListTile({super.key, required this.dose, required this.onTap});

  final Dose dose;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final time = Formatters.time(context, dose.scheduledAt);
    final details = [dose.amount, ?dose.meal?.label].join(' · ');
    final chip = StatusChip(dose.status.kind, dense: true);
    // With large text the chip no longer fits beside the name: stack it.
    final stacked = MediaQuery.textScalerOf(context).scale(14) > 20;

    return Semantics(
      button: true,
      onTap: onTap,
      label: '$time, ${dose.title}, $details, ${dose.status.kind.label}',
      excludeSemantics: true,
      child: InkWell(
        onTap: onTap,
        child: ConstrainedBox(
          constraints: const BoxConstraints(minHeight: 72),
          child: Padding(
            padding: const EdgeInsets.symmetric(
              horizontal: AppSpacing.md,
              vertical: AppSpacing.sm,
            ),
            child: Row(
              children: [
                SizedBox(
                  width: 88,
                  child: Text(
                    time,
                    style: text.titleSmall?.copyWith(
                      fontFeatures: AppText.tabular,
                    ),
                  ),
                ),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    mainAxisSize: MainAxisSize.min,
                    children: [
                      Text(dose.title, style: text.titleMedium),
                      const SizedBox(height: 2),
                      Text(details, style: text.bodyMedium),
                      if (stacked) ...[
                        const SizedBox(height: AppSpacing.xxs),
                        chip,
                      ],
                    ],
                  ),
                ),
                if (!stacked) ...[const SizedBox(width: AppSpacing.xs), chip],
              ],
            ),
          ),
        ),
      ),
    );
  }
}
