import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/routing/routes.dart';
import '../../../../app/theme/app_icons.dart';
import '../../../../app/theme/app_spacing.dart';
import '../../../../app/theme/app_tokens.dart';
import '../../../schedule/data/dose.dart';

/// Today's progress, deliberately quieter than the next dose (D-043): a
/// count, a slim bar and, only when needed, a link to missed doses.
class TodayProgress extends StatelessWidget {
  const TodayProgress({super.key, required this.doses});

  final List<Dose> doses;

  @override
  Widget build(BuildContext context) {
    final text = Theme.of(context).textTheme;
    final taken = doses.where((d) => d.status == DoseStatus.taken).length;
    final missed = doses.where((d) => d.status == DoseStatus.missed).length;
    final total = doses.length;

    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        Semantics(
          label: 'Today: $taken of $total doses taken',
          excludeSemantics: true,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              Wrap(
                alignment: WrapAlignment.spaceBetween,
                spacing: AppSpacing.xs,
                children: [
                  Text("Today's progress", style: text.titleSmall),
                  Text('$taken of $total taken', style: text.bodyMedium),
                ],
              ),
              const SizedBox(height: AppSpacing.xs),
              ClipRRect(
                borderRadius: BorderRadius.circular(AppRadius.pill),
                child: LinearProgressIndicator(
                  value: total == 0 ? 0 : taken / total,
                ),
              ),
            ],
          ),
        ),
        if (missed > 0) _MissedLink(count: missed),
      ],
    );
  }
}

class _MissedLink extends StatelessWidget {
  const _MissedLink({required this.count});

  final int count;

  @override
  Widget build(BuildContext context) {
    final color = context.tokens.missed.foreground;
    final label = count == 1 ? '1 dose missed' : '$count doses missed';
    return Align(
      alignment: AlignmentDirectional.centerStart,
      child: TextButton.icon(
        onPressed: () => context.go(Routes.schedule),
        style: TextButton.styleFrom(
          foregroundColor: color,
          padding: EdgeInsets.zero,
        ),
        icon: const Icon(AppIcons.missed, size: 18),
        label: Text('$label · Review'),
      ),
    );
  }
}
