import { Component, Input } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { ComfortSpectrumLevel } from '../comfort-spectrum-level/comfort-spectrum-level';

@Component({
	selector: 'app-income-department',
	imports: [
		SharedModule,
		ComfortSpectrumLevel,
	],
	templateUrl: './income-department.html',
	styleUrl: './income-department.scss',
})
export class IncomeDepartment {
	@Input() collapsed: boolean = true;

}
