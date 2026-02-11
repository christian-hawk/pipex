import { ComponentFixture, TestBed } from '@angular/core/testing';

import { WealthJourney } from './wealth-journey';

describe('WealthJourney', () => {
  let component: WealthJourney;
  let fixture: ComponentFixture<WealthJourney>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [WealthJourney]
    })
    .compileComponents();

    fixture = TestBed.createComponent(WealthJourney);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
