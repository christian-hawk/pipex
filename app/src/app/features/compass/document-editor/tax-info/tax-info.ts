import { Component, Input } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';

@Component({
	selector: 'app-tax-info',
	imports: [
		SharedModule,
	],
	templateUrl: './tax-info.html',
	styleUrl: './tax-info.scss',
})
export class TaxInfo {
	@Input() collapsed: boolean = true;

}
