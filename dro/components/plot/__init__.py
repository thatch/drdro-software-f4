def position_mm(axis):
    """Plot geometry and tolerances use mm. Linear axes report display units."""
    return axis.scaledPosition / float(axis.formats.factor)
