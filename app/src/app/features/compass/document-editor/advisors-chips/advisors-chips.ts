import { Component, Input, OnInit, ViewEncapsulation } from '@angular/core';
import { BaseAppComponent } from '@app/shared/components/base-app.component';
import { CompassService } from '../../compass.service';
import { SharedModule } from '@app/shared/shared.module';
import { ChipModule } from 'primeng/chip';
import { CompassApi } from '../../compass.api';

@Component({
	selector: 'app-advisors-chips',
	imports: [
		SharedModule,
		ChipModule,
	],
	providers: [
		CompassService, CompassApi,
	],
	templateUrl: './advisors-chips.html',
	styleUrl: './advisors-chips.scss',
	encapsulation: ViewEncapsulation.None,
})
export class AdvisorsChips extends BaseAppComponent implements OnInit {
	@Input() type: "preparation" | "reviewers" = "reviewers";
	public advisors: string[] = [];
	public selected: string[] = ["Joe"];

	constructor (
		private compassService: CompassService,
	) { super(); }

	ngOnInit(): void {
		this.loadAdvisors();
	}

	public async loadAdvisors() {
		this.advisors = await this.compassService.getAdvisors();
	}

	public toggleAdvisor(advisor: string) {
		const idx = this.selected.indexOf(advisor);
		if (idx > -1) {
			this.selected.splice(idx, 1);
		} else {
			this.selected.push(advisor);
		}
		this.refresh();
	}

}
