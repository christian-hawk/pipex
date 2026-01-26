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
		if (this.type === "preparation") {
			const advisors = this.compassService.getAdvisors();
			// Shuffle advisors array
			const shuffled = advisors
				.map(value => ({ value, sort: Math.random() }))
				.sort((a, b) => a.sort - b.sort)
				.map(({ value }) => value);
			// Pick half (rounded down)
			const half = Math.floor(shuffled.length / 2);
			this.advisors = shuffled.slice(0, half);
		} else if (this.type === "reviewers") {
			this.advisors = this.compassService.getAdvisors();
		}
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
