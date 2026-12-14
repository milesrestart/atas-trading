using System.ComponentModel;
using System.ComponentModel.DataAnnotations;
using ATAS.Indicators;

namespace AtasCustomIndicators;

[DisplayName("Custom SMA Template")]
public class SampleSmaIndicator : Indicator
{
    private readonly ValueDataSeries _smaSeries = new("SMA");
    private int _period = 14;

    [Display(Name = "Period", Order = 10)]
    [Range(1, 500)]
    public int Period
    {
        get => _period;
        set
        {
            if (_period == value)
                return;
            _period = value;
            RecalculateValues();
        }
    }

    public SampleSmaIndicator()
    {
        DataSeries[0] = _smaSeries;
    }

    protected override void OnCalculate(int bar, decimal value)
    {
        var start = Math.Max(0, bar - _period + 1);
        var count = bar - start + 1;
        decimal sum = 0;

        for (var i = start; i <= bar; i++)
        {
            sum += GetCandle(i).Close;
        }

        _smaSeries[bar] = sum / count;
    }
}
