import 'package:material_ui/material_ui.dart';

import '../../core/widgets/feedback/state_views.dart';
import '../../core/widgets/layout/app_scaffold.dart';

/// Temporary stand-in for a tab whose screen arrives in a later batch, so
/// navigation is never broken (doc/UI_DESIGN_SPEC.md §6). Delete each use
/// as its real screen lands; delete this file once none remain.
class PendingScreen extends StatelessWidget {
  const PendingScreen({
    super.key,
    required this.title,
    required this.batch,
    this.actions = const [],
  });

  final String title;
  final String batch;
  final List<Widget> actions;

  @override
  Widget build(BuildContext context) {
    return AppScaffold(
      title: title,
      actions: actions,
      scrollable: false,
      body: EmptyState(
        title: '$title is on its way',
        message: 'This screen is being built in batch $batch.',
      ),
    );
  }
}
