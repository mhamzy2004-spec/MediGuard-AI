import 'dart:typed_data';

import 'package:material_ui/material_ui.dart';

import '../../../../app/theme/app_spacing.dart';
import '../../../../core/widgets/media/app_image.dart';

class MedicineScanFrame extends StatelessWidget {
  const MedicineScanFrame({super.key, this.photo});

  final Uint8List? photo;

  @override
  Widget build(BuildContext context) {
    final scheme = Theme.of(context).colorScheme;
    final text = Theme.of(context).textTheme;

    final maxHeight = (MediaQuery.sizeOf(context).height * 0.45).clamp(
      240.0,
      520.0,
    );

    return ConstrainedBox(
      constraints: BoxConstraints(maxHeight: maxHeight),
      child: AspectRatio(
        aspectRatio: 4 / 3,
        child: DecoratedBox(
          decoration: BoxDecoration(
            color: scheme.primaryContainer.withValues(alpha: 0.5),
            borderRadius: BorderRadius.circular(AppRadius.card),
          ),
          child: CustomPaint(
            foregroundPainter: _CornerGuides(scheme.primary),
            child: Padding(
              padding: const EdgeInsets.all(AppSpacing.md),
              child: photo != null
                  ? AppImage.memory(
                      photo!,
                      alt: 'Selected medicine packaging',
                      fit: BoxFit.contain,
                      borderRadius: AppRadius.control,
                    )
                  : Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Icon(
                          Icons.medication_outlined,
                          size: 52,
                          color: scheme.primary,
                        ),
                        const SizedBox(height: AppSpacing.sm),
                        Text(
                          'Place the medicine box inside the frame',
                          style: text.titleSmall,
                          textAlign: TextAlign.center,
                        ),
                      ],
                    ),
            ),
          ),
        ),
      ),
    );
  }
}

class _CornerGuides extends CustomPainter {
  _CornerGuides(this.color);

  final Color color;

  @override
  void paint(Canvas canvas, Size size) {
    const inset = 10.0;
    const arm = 30.0;

    final paint = Paint()
      ..color = color
      ..strokeWidth = 4
      ..strokeCap = StrokeCap.round
      ..style = PaintingStyle.stroke;

    final l = inset;
    final t = inset;
    final r = size.width - inset;
    final b = size.height - inset;

    for (final (x, y, dx, dy) in [
      (l, t, 1.0, 1.0),
      (r, t, -1.0, 1.0),
      (l, b, 1.0, -1.0),
      (r, b, -1.0, -1.0),
    ]) {
      canvas
        ..drawLine(Offset(x, y), Offset(x + arm * dx, y), paint)
        ..drawLine(Offset(x, y), Offset(x, y + arm * dy), paint);
    }
  }

  @override
  bool shouldRepaint(_CornerGuides oldDelegate) => oldDelegate.color != color;
}
