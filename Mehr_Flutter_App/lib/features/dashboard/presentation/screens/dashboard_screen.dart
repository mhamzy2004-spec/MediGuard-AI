import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/routing/routes.dart';
import '../../../../app/shell/top_bar_actions.dart';
import '../../../../app/theme/app_breakpoints.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../core/utils/clock.dart';
import '../../../../core/utils/formatters.dart';
import '../../../../core/widgets/feedback/state_views.dart';
import '../../../../core/widgets/layout/app_scaffold.dart';
import '../../../auth/presentation/providers/session_provider.dart';
import '../../../schedule/data/dose.dart';
import '../../../schedule/presentation/providers/dose_providers.dart';
import '../widgets/add_prescription_tile.dart';
import '../widgets/coming_up_list.dart';
import '../widgets/next_dose_card.dart';
import '../widgets/today_progress.dart';

/// S7 Home (redesign brief §5, D-043), built around one question: "What
/// medicine do I take next?" One dominant next-dose card, then quieter
/// progress, a short preview of what's coming and one way to add a
/// prescription.
class DashboardScreen extends ConsumerWidget {
  const DashboardScreen({super.key});

  static String greeting(DateTime now) => switch (now.hour) {
    < 12 => 'Good morning',
    < 17 => 'Good afternoon',
    _ => 'Good evening',
  };

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final now = ref.watch(clockProvider)();
    final doses = ref.watch(dosesOnProvider(now.dateOnly));
    final name = ref.watch(sessionProvider).value?.firstName ?? '';
    final wide = context.windowSize == WindowSize.expanded;

    return AppScaffold(
      title: name.isEmpty ? greeting(now) : '${greeting(now)}, $name',
      subtitle: Formatters.shortDay(now),
      demoReason:
          'Your real doses will show once the server links your account to '
          'your prescriptions.',
      actions: const [TopBarActions()],
      maxWidth: wide ? AppSizes.maxContentWidth : AppSizes.maxFormWidth,
      body: switch (doses) {
        AsyncData(:final value) => _Content(doses: value, wide: wide),
        AsyncError() => SizedBox(
          height: 320,
          child: ErrorView(
            message: "Today's doses couldn't be loaded. Try again.",
            onRetry: () => ref.invalidate(dosesOnProvider(now.dateOnly)),
          ),
        ),
        _ => const SizedBox(
          height: 320,
          child: LoadingView(label: "Loading today's doses"),
        ),
      },
    );
  }
}

class _Content extends StatelessWidget {
  const _Content({required this.doses, required this.wide});

  final List<Dose> doses;
  final bool wide;

  @override
  Widget build(BuildContext context) {
    if (doses.isEmpty) {
      return SizedBox(
        height: 360,
        child: EmptyState(
          title: 'No doses today',
          message: 'Add a prescription to see your doses here.',
          actionLabel: 'Add prescription',
          onAction: () => context.go(Routes.scan),
        ),
      );
    }
    final next =
        doses.where((d) => d.status == DoseStatus.due).firstOrNull ??
        doses.where((d) => d.status == DoseStatus.upcoming).firstOrNull;
    final comingUp = doses
        .where(
          (d) =>
              d != next &&
              (d.status == DoseStatus.due || d.status == DoseStatus.upcoming),
        )
        .toList();
    final allDone = doses.every((d) => !d.isOpen);

    const gap = SizedBox(height: AppSpacing.xl, width: AppSpacing.xxl);
    final primary = [
      NextDoseCard(dose: next, allDone: allDone),
      gap,
      TodayProgress(doses: doses),
    ];
    final secondary = [
      ComingUpList(doses: comingUp),
      gap,
      const AddPrescriptionTile(),
    ];

    if (wide) {
      return Row(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          for (final (i, column) in [primary, secondary].indexed) ...[
            if (i > 0) gap,
            Expanded(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: column,
              ),
            ),
          ],
        ],
      );
    }
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [...primary, gap, ...secondary],
    );
  }
}
