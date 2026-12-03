import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/layout/app_card.dart';
import '../../../../core/widgets/status/status_chip.dart';
import '../../../schedule/data/dose.dart';
import '../../../schedule/presentation/dose_status_ui.dart';

/// Only the prescribed details of one dose (doc/UI_DESIGN_SPEC.md §10):
/// medicine, strength, amount, time and meal instruction.
class DoseDetailsCard extends StatelessWidget {
  const DoseDetailsCard({super.key, required this.dose});

  final Dose dose;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final scheme = Theme.of(context).colorScheme;
    return AppCard(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              CircleAvatar(
                radius: 24,
                backgroundColor: scheme.primaryContainer,
                child: Icon(
                  AppIcons.medicine,
                  size: 24,
                  color: scheme.onPrimaryContainer,
                ),
              ),
              const SizedBox(width: AppSpacing.md),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(dose.title, style: text.titleLarge),
                    Text('Take ${dose.amount}', style: text.bodyLarge),
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: AppSpacing.md),
          _Line(
            icon: AppIcons.time,
            text: 'Scheduled for ${Formatters.time(context, dose.scheduledAt)}',
          ),
          if (dose.meal != null)
            _Line(icon: AppIcons.meal, text: dose.meal!.label),
          _Line(
            icon: AppIcons.schedule,
            text: dose.endDate == null
                ? 'Since ${Formatters.shortDate(dose.startDate)}, no end date'
                : '${Formatters.shortDate(dose.startDate)} – '
                      '${Formatters.shortDate(dose.endDate!)}',
          ),
          if (dose.snoozedUntil != null && dose.isOpen)
            _Line(
              icon: AppIcons.snooze,
              text:
                  'Snoozed until ${Formatters.time(context, dose.snoozedUntil!)}',
            ),
          if (dose.respondedAt != null)
            _Line(
              icon: dose.status.kind.icon,
              text:
                  'Recorded at ${Formatters.time(context, dose.respondedAt!)}',
            ),
          const SizedBox(height: AppSpacing.sm),
          StatusChip(dose.status.kind),
        ],
      ),
    );
  }
}

class _Line extends StatelessWidget {
  const _Line({required this.icon, required this.text});

  final IconData icon;
  final String text;

  @override
  Widget build(BuildContext context) {
    final style = Theme.of(context).textTheme.bodyLarge;
    return Padding(
      padding: const EdgeInsets.only(bottom: AppSpacing.xs),
      child: Row(
        children: [
          Icon(
            icon,
            size: 20,
            color: Theme.of(context).textTheme.bodyMedium?.color,
          ),
          const SizedBox(width: AppSpacing.sm),
          Expanded(child: Text(text, style: style)),
        ],
      ),
    );
  }
}
