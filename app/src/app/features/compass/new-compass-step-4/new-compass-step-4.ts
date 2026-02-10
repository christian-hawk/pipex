import { Component, Input } from '@angular/core';
import { SharedModule } from '@app/shared/shared.module';
import { CompassApi } from '../compass.api';
import { CompassExporterService } from '../compass-exporter.service';
import { BaseAppComponent } from '@app/shared/components/base-app.component';

@Component({
	selector: 'app-new-compass-step-4',
	imports: [
		SharedModule,
	],
	providers: [
		CompassApi,
		CompassExporterService,
	],
	templateUrl: './new-compass-step-4.html',
	styleUrl: './new-compass-step-4.scss',
})
export class NewCompassStep4 extends BaseAppComponent {
	@Input({ required: true }) compassId!: string;

	constructor (
		private service: CompassExporterService,
	) { super(); }

	exportWord() {
		this.setLoading(true);
		this.service.exportWord(this.compassId)
			.then(() => this.setLoading(false))
			.catch((err) => this.setLoading(false));
	}

	exportExcel() {
		this.setLoading(true);
		this.service.exportExcel(this.compassId)
			.then(() => this.setLoading(false))
			.catch((err) => this.setLoading(false));
	}

	exportBoth() {
		this.setLoading(true);
		this.service.exportBoth(this.compassId)
			.then(() => this.setLoading(false))
			.catch((err) => this.setLoading(false));
	}

}
