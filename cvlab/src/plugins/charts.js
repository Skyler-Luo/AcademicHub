import { use } from 'echarts/core'
import { BarChart, LineChart, PieChart } from 'echarts/charts'
import { GridComponent, LegendComponent, TooltipComponent } from 'echarts/components'
import { CanvasRenderer } from 'echarts/renderers'
import { LabelLayout } from 'echarts/features'

use([CanvasRenderer, GridComponent, LegendComponent, TooltipComponent,
  BarChart, LineChart, PieChart, LabelLayout])

export { init, graphic } from 'echarts/core'
