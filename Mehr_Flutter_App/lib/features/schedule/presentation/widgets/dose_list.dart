import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_spacing.dart';
import '../../data/dose.dart';
import 'medicine_list_tile.dart';

/// Doses grouped in one card, separated by hairlines (list style).
class DoseList extends StatelessWidget {
  const DoseList({super.key, required this.doses, required this.onOpen});

  final List<Dose> doses;
  final ValueChanged<Dose> onOpen;

  @override
  Widget build(BuildContext context) {
    return Card(
      clipBehavior: Clip.antiAlias,
      child: Column(
        children: [
          for (final (i, dose) in doses.indexed) ...[
            if (i > 0) const Divider(indent: AppSpacing.md),
            MedicineListTile(dose: dose, onTap: () => onOpen(dose)),
          ],
        ],
      ),
    );
  }
}
