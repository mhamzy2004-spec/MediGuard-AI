import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/routing/routes.dart';
import '../../../../app/routing/tab_navigation.dart';
import '../../../../app/shell/top_bar_actions.dart';
import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/utils/clock.dart';
import '../../../../core/widgets/feedback/state_views.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';
import '../../data/dose.dart';
import '../providers/dose_providers.dart';
import '../widgets/date_strip.dart';
import '../widgets/day_part.dart';
import '../widgets/dose_list.dart';

/// S19 Medication calendar (doc/UI_DESIGN_SPEC.md §9 "Medication
/// Schedule"): pick a day, see its doses grouped by part of the day.
class MedicationCalendarScreen extends ConsumerStatefulWidget {
  const MedicationCalendarScreen({super.key});

  @override
  ConsumerState<MedicationCalendarScreen> createState() =>
      _MedicationCalendarScreenState();
}

class _MedicationCalendarScreenState
    extends ConsumerState<MedicationCalendarScreen> {
  late DateTime _selected = ref.read(clockProvider)().dateOnly;

  @override
  Widget build(BuildContext context) {
    final today = ref.watch(clockProvider)().dateOnly;
    final doses = ref.watch(dosesOnProvider(_selected));

    return AppScaffold(
      title: 'Schedule',
      demoReason:
          'Your real schedule will show once the server links your account '
          'to your prescriptions.',
      actions: const [TopBarActions()],
      maxWidth: AppSizes.maxFormWidth + 160,
      body: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          DateStrip(
            today: today,
            selected: _selected,
            onSelected: (d) => setState(() => _selected = d),
          ),
          const SizedBox(height: AppSpacing.md),
          switch (doses) {
            AsyncData(:final value) when value.isEmpty => const SizedBox(
              height: 280,
              child: EmptyState(
                icon: AppIcons.schedule,
                title: 'No doses on this day',
                message: 'Pick another day, or scan a prescription to add medicines.',
              ),
            ),
            AsyncData(:final value) => _GroupedDoses(doses: value),
            AsyncError() => SizedBox(
              height: 280,
              child: ErrorView(
                message: "This day's doses couldn't be loaded. Try again.",
                onRetry: () => ref.invalidate(dosesOnProvider(_selected)),
              ),
            ),
            _ => const SizedBox(
              height: 280,
              child: LoadingView(label: 'Loading doses'),
            ),
          },
        ],
      ),
    );
  }
}

class _GroupedDoses extends StatelessWidget {
  const _GroupedDoses({required this.doses});

  final List<Dose> doses;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        for (final part in DayPart.values)
          if (doses.where((d) => DayPart.of(d.scheduledAt) == part).toList()
              case final group when group.isNotEmpty) ...[
            Padding(
              padding: const EdgeInsets.only(
                top: AppSpacing.xs,
                bottom: AppSpacing.xs,
              ),
              child: Semantics(
                header: true,
                child: Row(
                  children: [
                    Icon(part.icon, size: 18, color: text.bodyMedium?.color),
                    const SizedBox(width: AppSpacing.xs),
                    Expanded(
                      child: Text(
                        part.label,
                        style: text.titleSmall?.copyWith(
                          color: text.bodyMedium?.color,
                        ),
                      ),
                    ),
                  ],
                ),
              ),
            ),
            DoseList(
              doses: group,
              onOpen: (dose) => context.pushInTab(Routes.dose(dose.id)),
            ),
            const SizedBox(height: AppSpacing.sm),
          ],
      ],
    );
  }
}
