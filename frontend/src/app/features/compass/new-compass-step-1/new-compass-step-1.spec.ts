import { ComponentFixture, TestBed } from '@angular/core/testing';

import { NewCompassStep1 } from './new-compass-step-1';

describe('NewCompassStep1', () => {
  let component: NewCompassStep1;
  let fixture: ComponentFixture<NewCompassStep1>;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [NewCompassStep1]
    })
    .compileComponents();

    fixture = TestBed.createComponent(NewCompassStep1);
    component = fixture.componentInstance;
    await fixture.whenStable();
  });

  it('should create', () => {
    expect(component).toBeTruthy();
  });
});
