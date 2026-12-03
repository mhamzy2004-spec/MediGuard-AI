import 'package:go_router/go_router.dart';
import 'package:material_ui/material_ui.dart';

import '../../../../app/routing/routes.dart';
import '../../../../app/routing/tab_navigation.dart';
import '../../../../core/widgets/layout/section_header.dart';
import '../../../schedule/data/dose.dart';
import '../../../schedule/presentation/widgets/dose_list.dart';

/// A short preview of what follows the next dose (D-043): at most
/// [maxRows] compact rows and a link to the full schedule.
class ComingUpList extends StatelessWidget {
  const ComingUpList({super.key, required this.doses, this.maxRows = 3});

  /// Upcoming doses after the next one, in time order.
  final List<Dose> doses;
  final int maxRows;

  @override
  Widget build(BuildContext context) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.stretch,
      children: [
        SectionHeader(
          title: 'Coming up',
          actionLabel: 'View schedule',
          onAction: () => context.go(Routes.schedule),
        ),
        if (doses.isEmpty)
          Text(
            'Nothing else is scheduled today.',
            style: Theme.of(context).textTheme.bodyMedium,
          )
        else
          DoseList(
            doses: doses.take(maxRows).toList(),
            onOpen: (d) => context.pushInTab(Routes.dose(d.id)),
          ),
      ],
    );
  }
}
